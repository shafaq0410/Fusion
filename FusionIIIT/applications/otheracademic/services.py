
from datetime import date

from django.contrib.auth.models import User

from applications.globals.models import HoldsDesignation
from applications.filetracking.sdk.methods import create_file
from notification.views import otheracademic_notif

from .models import LeaveFormTable, LeavePG, BonafideFormTableUpdated, AssistantshipClaimFormStatusUpd
from .constants import (
    NOTIF_UG_LEAVE_HOD,
    NOTIF_PG_LEAVE_TA,
    NOTIF_BONAFIDE,
    ACTOR_STUDENT,
)




def _get_user_designation(user):
    """Return the first Designation object held by the given user."""
    designations = HoldsDesignation.objects.filter(user=user)
    return list(designations)[0].designation




def submit_ug_leave_service(user, data, file):
    """
    Create a UG leave record, attach a file-tracking entry, and notify the HOD.

    Args:
        user:  The Django User instance of the student submitting the form.
        data:  A dict-like object (e.g. request.POST) with form fields.
        file:  The uploaded file object (or None).

    Returns:
        The newly created LeaveFormTable instance.

    Raises:
        User.DoesNotExist: if hod_credential does not match any user.
    """
    hodname = data.get('hod_credential')
    hod_user = User.objects.get(username=hodname)

    leave = LeaveFormTable.objects.create(
        student_name=user.first_name + user.last_name,
        roll_no=user.extrainfo,
        date_from=data.get('date_from'),
        date_to=data.get('date_to'),
        leave_type=data.get('leave_type'),
        upload_file=file,
        address=data.get('address'),
        purpose=data.get('purpose'),
        date_of_application=date.today(),
        approved=False,
        rejected=False,
        hod=hodname,
    )

    uploader_designation = _get_user_designation(user)

    create_file(
        uploader=user.username,
        uploader_designation=uploader_designation,
        receiver=hod_user,
        receiver_designation=ACTOR_STUDENT,
        src_module='otheracademic',
        src_object_id=leave.id,
        file_extra_JSON={'value': 2},
        attached_file=None,
        subject='ug_leave',
    )

    otheracademic_notif(user, hod_user, NOTIF_UG_LEAVE_HOD, leave.id, ACTOR_STUDENT, 'A new leave application')

    return leave




def submit_pg_leave_service(user, data, file):
    """
    Create a PG leave record, attach a file-tracking entry, and notify the TA supervisor.

    Args:
        user:  The Django User instance of the PG student submitting the form.
        data:  A dict-like object (e.g. request.POST) with form fields.
        file:  The uploaded file object (or None).

    Returns:
        The newly created LeavePG instance.

    Raises:
        User.DoesNotExist: if ta_supervisor or thesis_credential does not match any user.
    """
    ta_username = data.get('ta_supervisor')
    thesis_username = data.get('thesis_credential')
    hodname = data.get('hod_credential')

    ta_user = User.objects.get(username=ta_username)

    leave = LeavePG.objects.create(
        student_name=user.first_name + user.last_name,
        roll_no=user.extrainfo,
        programme=user.extrainfo.student.programme,
        discipline=user.extrainfo.department,
        Semester=data.get('Semester'),
        date_from=data.get('date_from'),
        date_to=data.get('date_to'),
        date_of_application=date.today(),
        upload_file=file,
        address=data.get('address'),
        purpose=data.get('purpose'),
        leave_type=data.get('leave_type'),
        ta_supervisor=ta_username,
        mobile_no=data.get('mobile_no'),
        parent_mobile_no=data.get('parent_mobile_no'),
        alt_mobile_no=data.get('alt_mobile_no'),
        ta_approved=False,
        ta_rejected=False,
        thesis_approved=False,
        thesis_rejected=False,
        hod_approved=False,
        hod_rejected=False,
        hod=hodname,
        thesis_supervisor=thesis_username,
    )

    uploader_designation = _get_user_designation(user)

    create_file(
        uploader=user.username,
        uploader_designation=uploader_designation,
        receiver=ta_user,
        receiver_designation=ACTOR_STUDENT,
        src_module='otheracademic',
        src_object_id=leave.id,
        file_extra_JSON={'value': 2},
        attached_file=None,
        subject='pg_leave',
    )

    otheracademic_notif(user, ta_user, NOTIF_PG_LEAVE_TA, leave.id, ACTOR_STUDENT, 'A new leave application')

    return leave



def submit_bonafide_service(user, data):
    """
    Create a bonafide request record and notify the academic admin.

    Args:
        user:  The Django User instance of the student.
        data:  A dict-like object (e.g. request.POST) with form fields.

    Returns:
        The newly created BonafideFormTableUpdated instance.
    """
    from applications.globals.models import Designation

    bonafide = BonafideFormTableUpdated.objects.create(
        student_names=user.first_name + user.last_name,
        roll_nos=user.extrainfo,
        branch_types=data.get('branch'),
        semester_types=data.get('semester'),
        purposes=data.get('purpose'),
        date_of_applications=data.get('date_of_application'),
        approve=False,
        reject=False,
        download_file='not available',
    )

    acad_admin_des = Designation.objects.get(name='acadadmin')
    from applications.globals.models import HoldsDesignation as HD
    acad_user_ids = HD.objects.filter(designation_id=acad_admin_des.id).values_list('user_id', flat=True)
    bonafide_receiver = User.objects.get(id=acad_user_ids[0])

    otheracademic_notif(
        user, bonafide_receiver, NOTIF_BONAFIDE, 1, ACTOR_STUDENT, 'A Bonafide application received'
    )

    return bonafide
