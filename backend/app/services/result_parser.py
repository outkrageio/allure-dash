"""Service for parsing Allure results from zip files."""

import json
import zipfile
from datetime import datetime
from io import BytesIO
from typing import BinaryIO

from sqlalchemy.orm import Session

from ..models import TestRun, TestCase, Label, Step, Attachment, Project
from ..schemas.allure import AllureResult, AllureStep, AllureAttachment
from ..utils.storage import save_attachment
from ..utils.exceptions import InvalidZipFileError


def parse_timestamp(ts: int | None) -> datetime | None:
    """Convert Unix timestamp in milliseconds to datetime."""
    if ts is None:
        return None
    return datetime.fromtimestamp(ts / 1000)


def calculate_duration(start: int | None, stop: int | None) -> int | None:
    """Calculate duration in milliseconds."""
    if start is None or stop is None:
        return None
    return stop - start


def process_steps(
    db: Session,
    test_case: TestCase,
    steps: list[AllureStep] | None,
    parent_step: Step | None,
    zip_file: zipfile.ZipFile,
    project_slug: str,
    run_id: int,
    sort_order: int = 0,
) -> list[Step]:
    """Recursively process steps and their nested steps."""
    if not steps:
        return []

    result = []
    for i, step_data in enumerate(steps):
        step = Step(
            test_case_id=test_case.id,
            parent_step_id=parent_step.id if parent_step else None,
            name=step_data.name,
            status=step_data.status,
            status_message=step_data.statusDetails.message if step_data.statusDetails else None,
            status_trace=step_data.statusDetails.trace if step_data.statusDetails else None,
            start_time=parse_timestamp(step_data.start),
            stop_time=parse_timestamp(step_data.stop),
            duration_ms=calculate_duration(step_data.start, step_data.stop),
            sort_order=sort_order + i,
        )
        db.add(step)
        db.flush()  # Get the step ID
        result.append(step)

        # Process step attachments
        if step_data.attachments:
            for att_data in step_data.attachments:
                process_attachment(db, test_case, step, att_data, zip_file, project_slug, run_id)

        # Process nested steps recursively
        if step_data.steps:
            nested_steps = process_steps(
                db, test_case, step_data.steps, step, zip_file, project_slug, run_id, sort_order + i * 100
            )
            result.extend(nested_steps)

    return result


def process_attachment(
    db: Session,
    test_case: TestCase,
    step: Step | None,
    att_data: AllureAttachment,
    zip_file: zipfile.ZipFile,
    project_slug: str,
    run_id: int,
) -> Attachment | None:
    """Process and save an attachment."""
    # Find the attachment file in the zip
    source = att_data.source
    file_content = None
    file_size = 0

    # Try to find the file in the zip (it might be in a subdirectory)
    for name in zip_file.namelist():
        if name.endswith(source) or source in name:
            file_content = zip_file.read(name)
            file_size = len(file_content)
            break

    # Save the file to storage
    file_path = None
    if file_content:
        file_path = save_attachment(project_slug, run_id, source, file_content)

    attachment = Attachment(
        test_case_id=test_case.id,
        step_id=step.id if step else None,
        name=att_data.name,
        source=source,
        content_type=att_data.type,
        file_path=file_path,
        file_size=file_size,
    )
    db.add(attachment)
    return attachment


def process_test_result(
    db: Session,
    test_run: TestRun,
    result_data: AllureResult,
    zip_file: zipfile.ZipFile,
    project_slug: str,
) -> TestCase:
    """Process a single test result and create database records."""
    # Create test case
    test_case = TestCase(
        test_run_id=test_run.id,
        uuid=result_data.uuid,
        history_id=result_data.historyId,
        test_case_id=result_data.testCaseId,
        name=result_data.name,
        full_name=result_data.fullName,
        description=result_data.description,
        description_html=result_data.descriptionHtml,
        status=result_data.status,
        status_message=result_data.statusDetails.message if result_data.statusDetails else None,
        status_trace=result_data.statusDetails.trace if result_data.statusDetails else None,
        stage=result_data.stage,
        start_time=parse_timestamp(result_data.start),
        stop_time=parse_timestamp(result_data.stop),
        duration_ms=calculate_duration(result_data.start, result_data.stop),
        parameters=[{"name": p.name, "value": p.value} for p in result_data.parameters] if result_data.parameters else None,
        links=[{"name": l.name, "url": l.url, "type": l.type} for l in result_data.links] if result_data.links else None,
    )
    db.add(test_case)
    db.flush()  # Get the test case ID

    # Process labels
    if result_data.labels:
        for label_data in result_data.labels:
            label = Label(
                test_case_id=test_case.id,
                name=label_data.name,
                value=label_data.value,
            )
            db.add(label)

    # Process steps
    if result_data.steps:
        process_steps(db, test_case, result_data.steps, None, zip_file, project_slug, test_run.id)

    # Process attachments
    if result_data.attachments:
        for att_data in result_data.attachments:
            process_attachment(db, test_case, None, att_data, zip_file, project_slug, test_run.id)

    return test_case


def parse_allure_zip(
    db: Session,
    project: Project,
    file_content: bytes,
) -> TestRun:
    """
    Parse an Allure results zip file and create database records.

    Args:
        db: Database session
        project: Project to add results to
        file_content: Content of the zip file

    Returns:
        Created TestRun object
    """
    try:
        zip_buffer = BytesIO(file_content)
        with zipfile.ZipFile(zip_buffer, 'r') as zip_file:
            # Find all result JSON files
            result_files = [
                name for name in zip_file.namelist()
                if name.endswith('-result.json')
            ]

            if not result_files:
                raise InvalidZipFileError("No Allure result files found in zip")

            # Create the test run
            test_run = TestRun(
                project_id=project.id,
                total_count=0,
                passed_count=0,
                failed_count=0,
                broken_count=0,
                skipped_count=0,
                unknown_count=0,
                duration_ms=0,
            )
            db.add(test_run)
            db.flush()  # Get the run ID

            # Process each result file
            min_start = None
            max_stop = None

            for result_file in result_files:
                try:
                    content = zip_file.read(result_file)
                    result_data = AllureResult.model_validate_json(content)

                    test_case = process_test_result(db, test_run, result_data, zip_file, project.slug)

                    # Update counts
                    test_run.total_count += 1
                    status = result_data.status.lower()
                    if status == 'passed':
                        test_run.passed_count += 1
                    elif status == 'failed':
                        test_run.failed_count += 1
                    elif status == 'broken':
                        test_run.broken_count += 1
                    elif status == 'skipped':
                        test_run.skipped_count += 1
                    else:
                        test_run.unknown_count += 1

                    # Track timing
                    if result_data.start:
                        if min_start is None or result_data.start < min_start:
                            min_start = result_data.start
                    if result_data.stop:
                        if max_stop is None or result_data.stop > max_stop:
                            max_stop = result_data.stop

                except json.JSONDecodeError as e:
                    # Skip invalid JSON files
                    continue
                except Exception as e:
                    # Log but continue processing other results
                    print(f"Error processing {result_file}: {e}")
                    continue

            # Calculate total duration
            if min_start and max_stop:
                test_run.duration_ms = max_stop - min_start

            db.commit()
            db.refresh(test_run)
            return test_run

    except zipfile.BadZipFile:
        raise InvalidZipFileError("Invalid zip file format")
