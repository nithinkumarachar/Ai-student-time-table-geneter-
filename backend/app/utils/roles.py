from enum import Enum


class UserRole(str, Enum):
    SUPER_ADMIN = "super_admin"
    COLLEGE_ADMIN = "college_admin"
    HOD = "hod"
    FACULTY = "faculty"
    STUDENT = "student"


ROLE_PERMISSIONS = {
    UserRole.SUPER_ADMIN: [
        "manage_all_colleges",
        "manage_all_users",
        "view_all_analytics"
    ],
    UserRole.COLLEGE_ADMIN: [
        "manage_college",
        "manage_college_users",
        "view_college_analytics"
    ],
    UserRole.HOD: [
        "manage_department",
        "manage_department_faculty",
        "view_department_timetable"
    ],
    UserRole.FACULTY: [
        "view_timetable",
        "manage_own_classes",
        "manage_student_attendance"
    ],
    UserRole.STUDENT: [
        "view_own_timetable",
        "view_own_attendance",
        "manage_own_study_plan"
    ]
}
