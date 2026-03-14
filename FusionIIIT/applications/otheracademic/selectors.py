

from .models import LeaveFormTable, LeavePG, BonafideFormTableUpdated, AssistantshipClaimFormStatusUpd




def get_pending_ug_leaves():
    """Return all UG leave requests that are neither approved nor rejected."""
    return LeaveFormTable.objects.filter(approved=False, rejected=False)


def get_ug_leaves_for_student(extra_info):
    """Return all UG leave requests submitted by a specific student."""
    return LeaveFormTable.objects.filter(roll_no=extra_info)


def get_ug_leaves_by_ids(leave_ids):
    """Return UG leave records matching the given list of IDs."""
    return LeaveFormTable.objects.filter(id__in=leave_ids)




def get_pending_pg_leaves():
    """Return all PG leave requests pending TA approval."""
    return LeavePG.objects.filter(ta_approved=False, ta_rejected=False)


def get_pg_leaves_for_student(extra_info):
    """Return all PG leave requests submitted by a specific student."""
    return LeavePG.objects.filter(roll_no=extra_info)


def get_pg_leaves_by_ids(leave_ids):
    """Return PG leave records matching the given list of IDs."""
    return LeavePG.objects.filter(id__in=leave_ids)




def get_pending_bonafide():
    """Return all bonafide requests that are neither approved nor rejected."""
    return BonafideFormTableUpdated.objects.filter(approve=False, reject=False)


def get_bonafide_for_student(extra_info):
    """Return all bonafide requests submitted by a specific student."""
    return BonafideFormTableUpdated.objects.filter(roll_nos=extra_info)




def get_pending_assistantship_ta():
    """Return assistantship claims pending TA approval."""
    return AssistantshipClaimFormStatusUpd.objects.filter(TA_approved=False, TA_rejected=False)


def get_pending_assistantship_thesis():
    """Return assistantship claims pending thesis supervisor approval."""
    return AssistantshipClaimFormStatusUpd.objects.filter(Ths_approved=False, Ths_rejected=False)


def get_pending_assistantship_hod():
    """Return assistantship claims pending HOD approval."""
    return AssistantshipClaimFormStatusUpd.objects.filter(HOD_approved=False, HOD_rejected=False)


def get_pending_assistantship_acad():
    """Return assistantship claims pending academic admin approval."""
    return AssistantshipClaimFormStatusUpd.objects.filter(Acad_approved=False, Acad_rejected=False)


def get_assistantship_for_student(extra_info):
    """Return assistantship claims submitted by a specific student."""
    return AssistantshipClaimFormStatusUpd.objects.filter(roll_no=extra_info)
