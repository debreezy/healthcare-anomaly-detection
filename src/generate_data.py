import pandas as pd
import numpy as np
import ipaddress

from faker import Faker
from datetime import datetime, timedelta

fake = Faker()
Faker.seed(42)
rng = np.random.default_rng(42) 


departments = [
    
    {
        "department_name": "Cardiology",
        "description": "Heart and cardiovascular care"
    },
    {
        "department_name": "Emergency",
        "description": "Emergency and urgent medical care"
    },
    {
        "department_name": "Neurology",
        "description": "Brain and nervous system care"
    },
    {
        "department_name": "Oncology",
        "description": "Cancer diagnosis and treatment"
    },
    {
        "department_name": "Billing",
        "description": "Patient billing and insurance claims"
    },
    {
        "department_name": "Administration",
        "description": "Hospital administration and HR"
    },
    {
        "department_name": "IT",
        "description": "Information technology and security"
    }
]

department_roles = {
    "Cardiology": ["Cardiologist", "Cardiac Nurse", "Cardiac Technician"],
    "Emergency": ["ER Doctor", "ER Nurse", "Paramedic"],
    "Neurology": ["Neurologist", "Neurosurgeon", "Neuro Nurse"],
    "Oncology": ["Oncologist", "Oncology Nurse", "Radiation Therapist"],
    "Billing": ["Billing Specialist", "Insurance Coordinator"],
    "Administration": ["HR Manager", "Admin Assistant"],
    "IT": ["IT Support Specialist", "Network Administrator", "Security Analyst"]
}

department_weights = {
    "Cardiology": 0.15,
    "Emergency": 0.20,
    "Neurology": 0.10,
    "Oncology": 0.10,
    "Billing": 0.15,
    "Administration": 0.15,
    "IT": 0.15
}


def generate_departments():
    department_data = []
    for department_id, dept in enumerate(departments, start=1):
        department_data.append({
            "department_id": department_id,
            "department_name": dept["department_name"],
            "description": dept["description"]
        })
    return department_data

def generate_employees(departments, devices, num_employees=100):
    if num_employees < 0:
        raise ValueError("num_employees must be zero or greater")
    if num_employees and not departments:
        raise ValueError("departments must not be empty")

    department_user_roles = {
        "Cardiology": "clinical_staff",
        "Emergency": "clinical_staff",
        "Neurology": "clinical_staff",
        "Oncology": "clinical_staff",
        "Billing": "billing_staff",
        "Administration": "administrative_staff",
        "IT": "it_staff"
    }
    access_levels = {
        "Cardiology": "high",
        "Emergency": "high",
        "Neurology": "high",
        "Oncology": "high",
        "Billing": "medium",
        "Administration": "medium",
        "IT": "high"
    }

    for dept in departments:
        if dept["department_name"] not in department_roles:
            raise ValueError(f"Unsupported department: {dept['department_name']}")

    weights = np.array([
        department_weights[dept["department_name"]]
        for dept in departments
    ], dtype=float)
    if weights.size:
        weights /= weights.sum()
    device_ids = [
        device["device_id"] if isinstance(device, dict) else device
        for device in (devices or [])
    ]

    today = datetime.now().date()
    employees = []

    for user_id in range(1, num_employees + 1):
        dept = departments[int(rng.choice(len(departments), p=weights))]
        department_name = dept["department_name"]
        job_title = str(rng.choice(department_roles[department_name]))

        if department_name == "Emergency":
            shift_hours = {
                "day": (6, 14),
                "evening": (14, 22),
                "night": (22, 6)
            }
            shift_hour, end_hour = shift_hours[
                str(rng.choice(list(shift_hours)))
            ]
        elif department_name == "IT":
            shift_hours = {
                "day": (8, 16),
                "evening": (16, 24)
            }
            shift_hour, end_hour = shift_hours[
                str(rng.choice(list(shift_hours)))
            ]
        else:
            shift_hour, end_hour = (8, 16)

        employees.append({
            "user_id": user_id,
            "employee_name": fake.name(),
            "department_id": dept["department_id"],
            "job_title": job_title,
            "user_role": department_user_roles[department_name],
            "access_level": access_levels[department_name],
            "employment_status": str(rng.choice(
                ["active", "on_leave", "terminated"],
                p=[0.85, 0.05, 0.10]
            )),
            "hire_date": today - timedelta(
                days=int(rng.integers(0, 20 * 365 + 1))
            ),
            "assigned_device": (
                str(rng.choice(device_ids)) if device_ids else None
            ),
            "allowed_start_hour": shift_hour,
            "allowed_end_hour": end_hour
        })

    return employees


def generate_devices(num_devices=100):
    if num_devices < 0:
        raise ValueError("num_devices must be zero or greater")

    device_types = ["workstation", "laptop", "tablet", "mobile"]
    operating_systems = [
        "Windows 11",
        "Ubuntu Linux",
        "macOS",
        "iOS",
        "Android"
    ]
    devices = []
    first_ip = int(ipaddress.IPv4Address("10.0.0.1"))

    for device_number in range(1, num_devices + 1):
        devices.append({
            "device_id": f"device-{device_number:04d}",
            "ip_address": str(ipaddress.IPv4Address(first_ip + device_number - 1)),
            "device_type": str(rng.choice(device_types)),
            "operating_system": str(rng.choice(operating_systems)),
            "device_status": str(rng.choice(
                ["active", "maintenance", "inactive"],
                p=[0.90, 0.05, 0.05]
            ))
        })

    return devices


def generate_patients(departments, num_patients=500):
    if num_patients < 0:
        raise ValueError("num_patients must be zero or greater")
    if num_patients and not departments:
        raise ValueError("departments must not be empty")

    weights = np.array([
        department_weights[dept["department_name"]]
        for dept in departments
    ], dtype=float)
    if weights.size:
        weights /= weights.sum()

    today = datetime.now().date()
    patients = []

    for patient_id in range(1, num_patients + 1):
        dept = departments[int(rng.choice(len(departments), p=weights))]
        patient_status = str(rng.choice(
            ["admitted", "outpatient", "discharged"],
            p=[0.25, 0.35, 0.40]
        ))
        admission_offset = int(rng.integers(0, 366))
        admission_date = today - timedelta(days=admission_offset)
        discharge_date = None

        if patient_status == "discharged":
            admission_offset = max(admission_offset, 1)
            admission_date = today - timedelta(days=admission_offset)
            length_of_stay = int(rng.integers(1, min(30, admission_offset) + 1))
            discharge_date = admission_date + timedelta(days=length_of_stay)

        patients.append({
            "patient_id": patient_id,
            "first_name": fake.first_name(),
            "last_name": fake.last_name(),
            "date_of_birth": fake.date_of_birth(minimum_age=0, maximum_age=100),
            "gender": str(rng.choice(
                ["female", "male", "non-binary", "unknown"],
                p=[0.48, 0.48, 0.02, 0.02]
            )),
            "department_id": dept["department_id"],
            "admission_date": admission_date,
            "discharge_date": discharge_date,
            "patient_status": patient_status
        })

    return patients


def _shift_hours(employee):
    start_hour = employee["allowed_start_hour"]
    end_hour = employee["allowed_end_hour"]
    if start_hour < end_hour:
        return list(range(start_hour, end_hour))
    if start_hour > end_hour:
        return list(range(start_hour, 24)) + list(range(0, end_hour))
    return []


def _is_within_allowed_hours(employee, event_timestamp):
    return event_timestamp.hour in _shift_hours(employee)


def generate_on_call_assignments(employees, assignments_per_employee=12):
    if assignments_per_employee < 0:
        raise ValueError("assignments_per_employee must be zero or greater")

    eligible_roles = {"clinical_staff", "billing_staff", "it_staff"}
    eligible_employees = [
        employee for employee in employees
        if employee["user_role"] in eligible_roles
    ]
    now = datetime.now()
    assignments = []

    for employee in eligible_employees:
        for week in range(assignments_per_employee):
            days_ago = week * 7 + int(rng.integers(1, 7))
            assignment_start = (
                now - timedelta(days=days_ago)
            ).replace(
                hour=int(rng.integers(0, 24)),
                minute=0,
                second=0,
                microsecond=0
            )
            duration_hours = int(rng.choice([8, 12]))
            assignments.append({
                "on_call_id": len(assignments) + 1,
                "user_id": employee["user_id"],
                "start_timestamp": assignment_start,
                "end_timestamp": assignment_start + timedelta(
                    hours=duration_hours
                ),
                "assignment_reason": "Scheduled after-hours coverage rotation"
            })

    return assignments


def _generate_access_timestamp(employee, now, assignments_by_user):
    shift_hours = _shift_hours(employee)
    if shift_hours and rng.random() < 0.9:
        selected_hour = int(rng.choice(shift_hours))
        days_ago = int(rng.integers(1, 91))
        access_date = (now - timedelta(days=days_ago)).date()
        return datetime(
            access_date.year,
            access_date.month,
            access_date.day,
            selected_hour,
            int(rng.integers(0, 60)),
            int(rng.integers(0, 60))
        )

    employee_assignments = assignments_by_user.get(employee["user_id"], [])
    if employee_assignments and rng.random() < 0.5:
        assignment = employee_assignments[
            int(rng.integers(0, len(employee_assignments)))
        ]
        duration_seconds = int(
            (assignment["end_timestamp"] - assignment["start_timestamp"])
            .total_seconds()
        )
        access_timestamp = assignment["start_timestamp"] + timedelta(
            seconds=int(rng.integers(0, duration_seconds))
        )
        if not _is_within_allowed_hours(employee, access_timestamp):
            return access_timestamp

    outside_hours = [
        hour for hour in range(24)
        if hour not in shift_hours
    ]
    if not outside_hours:
        outside_hours = shift_hours
    selected_hour = int(rng.choice(outside_hours))
    days_ago = int(rng.integers(1, 91))
    access_date = (now - timedelta(days=days_ago)).date()
    return datetime(
        access_date.year,
        access_date.month,
        access_date.day,
        selected_hour,
        int(rng.integers(0, 60)),
        int(rng.integers(0, 60))
    )


def generate_audit_records(
    employees,
    patients,
    num_records=5000,
    on_call_assignments=None
):
    if num_records < 0:
        raise ValueError("num_records must be zero or greater")
    if num_records and not employees:
        raise ValueError("employees must not be empty")
    if num_records and not patients:
        raise ValueError("patients must not be empty")

    actions = [
        "CREATE",
        "READ",
        "UPDATE",
        "DELETE",
        "EXPORT",
        "PRINT",
        "QUERY",
        "BREAK_GLASS"
    ]
    now = datetime.now()
    audit_records = []
    assignments_by_user = {}
    for assignment in on_call_assignments or []:
        assignments_by_user.setdefault(assignment["user_id"], []).append(
            assignment
        )

    access_reasons_by_role = {
        "clinical_staff": {
            "CREATE": "Document clinical care for the patient",
            "READ": "Review the chart to support diagnosis or treatment",
            "UPDATE": "Update clinical documentation for the care team",
            "DELETE": "Correct a clinical documentation error under the approved workflow",
            "EXPORT": "Export records for authorized care coordination",
            "PRINT": "Print clinical records for treatment",
            "QUERY": "Run an authorized clinical query",
            "BREAK_GLASS": "Emergency clinical access for immediate patient care"
        },
        "billing_staff": {
            "CREATE": "Create billing documentation for a patient encounter",
            "READ": "Review billing details for claims processing",
            "UPDATE": "Update patient billing or insurance information",
            "DELETE": "Correct a duplicate billing entry",
            "EXPORT": "Export approved claims data for payment processing",
            "PRINT": "Print billing documentation for claim review",
            "QUERY": "Run an authorized billing query"
        },
        "administrative_staff": {
            "CREATE": "Create an administrative records-processing entry",
            "READ": "Review registration or records-management information",
            "UPDATE": "Update administrative or registration information",
            "DELETE": "Correct a duplicate administrative entry under the approved workflow",
            "EXPORT": "Export approved administrative records for operations",
            "PRINT": "Print administrative documents for records processing",
            "QUERY": "Run an authorized administrative records query",
            "BREAK_GLASS": "Emergency administrative coordination for a time-critical patient-care incident"
        },
        "it_staff": {
            "CREATE": "Create an approved technical-support record",
            "READ": "Inspect the minimum necessary record for an approved system-support investigation",
            "UPDATE": "Update an approved interface or technical-support record",
            "DELETE": "Remove a duplicate technical reference under an approved change",
            "EXPORT": "Export minimum-necessary data for approved interface validation",
            "PRINT": "Print a technical incident report with only necessary patient identifiers",
            "QUERY": "Run an approved diagnostic query using minimum-necessary data"
        }
    }
    break_glass_reasons_by_role = {
        "clinical_staff": [
            "Emergency treatment needed while the responsible care team was unavailable",
            "Urgent access needed to stabilize the patient",
            "Emergency access during an active clinical incident"
        ],
        "administrative_staff": [
            "Emergency coordination needed while the responsible clinical team was unavailable",
            "Urgent administrative escalation supporting a time-critical care incident",
            "Incident coordination requires minimum-necessary patient context"
        ]
    }

    for event_id in range(1, num_records + 1):
        employee = employees[int(rng.integers(0, len(employees)))]
        patient = patients[int(rng.integers(0, len(patients)))]
        event_timestamp = _generate_access_timestamp(
            employee, now, assignments_by_user
        )
        within_allowed_hours = _is_within_allowed_hours(
            employee, event_timestamp
        )
        available_actions = actions
        if employee["user_role"] not in {
            "clinical_staff",
            "administrative_staff"
        } or (
            employee["user_role"] == "administrative_staff"
            and within_allowed_hours
        ):
            available_actions = [
                candidate for candidate in actions
                if candidate != "BREAK_GLASS"
            ]
        action = str(rng.choice(available_actions))

        if action in ("EXPORT", "QUERY"):
            records_requested = int(rng.integers(10, 101))
        elif action in ("READ", "PRINT"):
            records_requested = int(rng.integers(1, 11))
        elif action == "BREAK_GLASS":
            records_requested = int(rng.integers(1, 6))
        else:
            records_requested = int(rng.integers(0, 6))

        access_status = str(rng.choice(["SUCCESS", "DENIED"], p=[0.96, 0.04]))
        break_glass_reason = None
        if action == "BREAK_GLASS":
            break_glass_reason = str(rng.choice(
                break_glass_reasons_by_role[employee["user_role"]]
            ))
            access_status = "SUCCESS"

        reason_for_access = access_reasons_by_role[
            employee["user_role"]
        ][action]
        if not within_allowed_hours:
            is_on_call = any(
                assignment["start_timestamp"] <= event_timestamp
                < assignment["end_timestamp"]
                for assignment in assignments_by_user.get(
                    employee["user_id"], []
                )
            )
            if is_on_call:
                reason_for_access = f"On-call access: {reason_for_access}"
            else:
                reason_for_access = (
                    f"After-hours access requiring review: {reason_for_access}"
                )
            if (
                employee["user_role"] == "administrative_staff"
                and action == "BREAK_GLASS"
                and break_glass_reason
            ):
                reason_for_access = (
                    "After-hours break-glass access requiring review: "
                    f"{break_glass_reason}"
                )
            elif (
                records_requested > 0
                and employee["user_role"] not in {
                    "clinical_staff",
                    "billing_staff",
                    "it_staff"
                }
            ):
                access_status = "DENIED"
                reason_for_access = (
                    "Denied by after-hours role policy. "
                    f"Original reason: {reason_for_access}"
                )

        records_accessed = (
            records_requested if access_status == "SUCCESS" else 0
        )

        audit_records.append({
            "event_id": event_id,
            "user_id": employee["user_id"],
            "event_timestamp": event_timestamp,
            "action": action,
            "records_requested": records_requested,
            "records_accessed": records_accessed,
            "reason_for_access": reason_for_access,
            "break_glass_reason": break_glass_reason,
            "patient_department_id": patient["department_id"],
            "device_id": employee["assigned_device"],
            "patient_id": patient["patient_id"],
            "access_status": access_status
        })

    return audit_records


def generate_authentication_events(employees, devices, num_attempts=5000):
    if num_attempts < 0:
        raise ValueError("num_attempts must be zero or greater")
    if num_attempts and not employees:
        raise ValueError("employees must not be empty")

    device_by_id = {
        device["device_id"]: device
        for device in (devices or [])
        if isinstance(device, dict)
    }
    now = datetime.now()
    events = []

    for attempt_id in range(1, num_attempts + 1):
        employee = employees[int(rng.integers(0, len(employees)))]
        device_id = employee.get("assigned_device")
        device = device_by_id.get(device_id)
        login_time = now - timedelta(seconds=int(rng.integers(
            12 * 60 * 60,
            90 * 24 * 60 * 60 + 12 * 60 * 60 + 1
        )))
        outcome = str(rng.choice(
            ["SUCCESS", "FAILED", "BLOCKED"],
            p=[0.96, 0.03, 0.01]
        ))
        session_id = f"session-{attempt_id:06d}" if outcome == "SUCCESS" else None
        event_type = {
            "SUCCESS": "LOGIN_SUCCESS",
            "FAILED": "LOGIN_FAILED",
            "BLOCKED": "LOGIN_BLOCKED"
        }[outcome]
        failure_reason = {
            "FAILED": "Invalid credentials",
            "BLOCKED": "Account blocked by access policy"
        }.get(outcome)

        events.append({
            "user_id": employee["user_id"],
            "device_id": device_id if device else None,
            "source_ip": device["ip_address"] if device else None,
            "session_id": session_id,
            "event_timestamp": login_time,
            "event_type": event_type,
            "failure_reason": failure_reason
        })

        if outcome == "SUCCESS":
            terminal_event = str(rng.choice(
                ["LOGOUT", "SESSION_TIMEOUT"],
                p=[0.9, 0.1]
            ))
            session_duration = int(rng.integers(1, 12 * 60 + 1))
            events.append({
                "user_id": employee["user_id"],
                "device_id": device_id if device else None,
                "source_ip": device["ip_address"] if device else None,
                "session_id": session_id,
                "event_timestamp": login_time + timedelta(minutes=session_duration),
                "event_type": terminal_event,
                "failure_reason": None
            })

    events.sort(key=lambda event: event["event_timestamp"])
    for auth_event_id, event in enumerate(events, start=1):
        event["auth_event_id"] = auth_event_id

    return events


def generate_administrative_actions(employees, num_events=1000):
    if num_events < 0:
        raise ValueError("num_events must be zero or greater")
    if num_events and not employees:
        raise ValueError("employees must not be empty")

    administrators = [
        employee for employee in employees
        if employee["user_role"] in {"administrative_staff", "it_staff"}
    ]
    if num_events and not administrators:
        raise ValueError(
            "employees must include administrative_staff or it_staff "
            "to generate administrative actions"
        )

    action_types = [
        "PRIVILEGE_CHANGE",
        "POLICY_UPDATE",
        "CONFIG_UPDATE",
        "ACCOUNT_PROVISION",
        "ACCOUNT_DEPROVISION"
    ]
    now = datetime.now()
    actions = []

    for event_id in range(1, num_events + 1):
        action_type = action_types[(event_id - 1) % len(action_types)]
        actor = administrators[int(rng.integers(0, len(administrators)))]
        target = employees[int(rng.integers(0, len(employees)))]
        target_user_id = None

        if action_type == "PRIVILEGE_CHANGE":
            target_user_id = target["user_id"]
            target_resource = "employee.access_level"
            old_value = target["access_level"]
            new_value = "medium" if old_value == "high" else "high"
            reason = "Approved access-level review"
        elif action_type == "POLICY_UPDATE":
            target_resource = str(rng.choice([
                "break_glass_policy",
                "session_timeout_policy",
                "export_policy"
            ]))
            old_value = "policy-version-1"
            new_value = "policy-version-2"
            reason = "Scheduled policy review"
        elif action_type == "CONFIG_UPDATE":
            target_resource = str(rng.choice([
                "session_timeout_minutes",
                "export_record_limit",
                "audit_retention_days"
            ]))
            old_value = str(int(rng.integers(15, 61)))
            new_value = str(int(rng.integers(61, 181)))
            reason = "Approved system configuration change"
        elif action_type == "ACCOUNT_PROVISION":
            target_user_id = target["user_id"]
            target_resource = f"employee-account:{target_user_id}"
            old_value = "NOT_PROVISIONED"
            new_value = "ACTIVE"
            reason = "Approved account provisioning request"
        else:
            target_user_id = target["user_id"]
            target_resource = f"employee-account:{target_user_id}"
            old_value = "ACTIVE"
            new_value = "DEPROVISIONED"
            reason = "Employee separation or access removal"

        actions.append({
            "admin_event_id": event_id,
            "actor_user_id": actor["user_id"],
            "target_user_id": target_user_id,
            "event_timestamp": now - timedelta(
                seconds=int(rng.integers(0, 90 * 24 * 60 * 60))
            ),
            "action_type": action_type,
            "target_resource": target_resource,
            "old_value": old_value,
            "new_value": new_value,
            "reason": reason,
            "action_status": str(rng.choice(
                ["SUCCESS", "FAILED"],
                p=[0.98, 0.02]
            ))
        })

    return actions


def generate_system_change_events(employees, num_events=1000):
    if num_events < 0:
        raise ValueError("num_events must be zero or greater")
    if num_events and not employees:
        raise ValueError("employees must not be empty")

    it_staff = [
        employee for employee in employees
        if employee["user_role"] == "it_staff"
    ]
    if num_events and not it_staff:
        raise ValueError(
            "employees must include it_staff to generate system changes"
        )

    change_types = [
        "PATCH",
        "SERVICE_RESTART",
        "INTEGRATION_API_CALL",
        "DATA_IMPORT"
    ]
    now = datetime.now()
    events = []

    for event_id in range(1, num_events + 1):
        change_type = change_types[(event_id - 1) % len(change_types)]
        initiator_user_id = None
        service_name = None
        device_id = None

        if change_type == "PATCH":
            actor = it_staff[int(rng.integers(0, len(it_staff)))]
            initiator_user_id = actor["user_id"]
            device_id = actor["assigned_device"]
            target_system = str(rng.choice([
                "EHR application server",
                "PostgreSQL database server",
                "operating system"
            ]))
            target_component = str(rng.choice([
                "security package",
                "application runtime",
                "database engine"
            ]))
            details = f"Applied synthetic patch version {int(rng.integers(1, 20))}"
        elif change_type == "SERVICE_RESTART":
            actor = it_staff[int(rng.integers(0, len(it_staff)))]
            initiator_user_id = actor["user_id"]
            device_id = actor["assigned_device"]
            target_system = "EHR infrastructure"
            target_component = str(rng.choice([
                "ehr-api",
                "database",
                "background-worker"
            ]))
            details = "Synthetic service restart event"
        elif change_type == "INTEGRATION_API_CALL":
            service_name = str(rng.choice([
                "lab-results-integration",
                "claims-integration",
                "patient-portal-integration"
            ]))
            target_system = str(rng.choice([
                "laboratory system",
                "claims gateway",
                "patient portal"
            ]))
            target_component = "integration API"
            details = f"Synthetic integration operation {str(rng.choice(['GET', 'POST', 'PUT']))}"
        else:
            service_name = str(rng.choice([
                "lab-import-service",
                "claims-import-service",
                "patient-data-import-service"
            ]))
            target_system = "EHR data platform"
            target_component = "data import job"
            details = f"Synthetic import batch {event_id:06d}"

        events.append({
            "system_event_id": event_id,
            "event_timestamp": now - timedelta(
                seconds=int(rng.integers(0, 90 * 24 * 60 * 60))
            ),
            "change_type": change_type,
            "initiator_user_id": initiator_user_id,
            "service_name": service_name,
            "device_id": device_id,
            "target_system": target_system,
            "target_component": target_component,
            "change_status": str(rng.choice(
                ["SUCCESS", "FAILED"],
                p=[0.98, 0.02]
            )),
            "details": details,
            "correlation_id": f"system-change-{event_id:06d}"
        })

    return events