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


def generate_audit_records(employees, patients, num_records=5000):
    if num_records < 0:
        raise ValueError("num_records must be zero or greater")
    if num_records and not employees:
        raise ValueError("employees must not be empty")
    if num_records and not patients:
        raise ValueError("patients must not be empty")

    actions = [
        "view_patient_record",
        "update_patient_record",
        "export_patient_records",
        "delete_patient_record"
    ]
    now = datetime.now()
    audit_records = []

    for event_id in range(1, num_records + 1):
        employee = employees[int(rng.integers(0, len(employees)))]
        patient = patients[int(rng.integers(0, len(patients)))]
        action = str(rng.choice(actions, p=[0.70, 0.15, 0.10, 0.05]))

        if action == "export_patient_records":
            records_accessed = int(rng.integers(10, 101))
        elif action == "view_patient_record":
            records_accessed = int(rng.integers(1, 11))
        else:
            records_accessed = int(rng.integers(0, 6))

        audit_records.append({
            "event_id": event_id,
            "user_id": employee["user_id"],
            "event_timestamp": now - timedelta(
                seconds=int(rng.integers(0, 90 * 24 * 60 * 60))
            ),
            "action": action,
            "records_accessed": records_accessed,
            "patient_department_id": patient["department_id"],
            "device_id": employee["assigned_device"],
            "patient_id": patient["patient_id"],
            "login_status": str(rng.choice(
                ["success", "failed", "blocked"],
                p=[0.96, 0.03, 0.01]
            ))
        })

    return audit_records