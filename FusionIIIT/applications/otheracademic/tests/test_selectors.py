from django.test import TestCase
from django.contrib.auth.models import User

from applications.globals.models import ExtraInfo
from ..models import LeaveFormTable, LeavePG, BonafideFormTableUpdated
from ..selectors import (
    get_pending_ug_leaves,
    get_pending_pg_leaves,
    get_pending_bonafide,
    get_ug_leaves_for_student,
    get_pg_leaves_for_student,
)


class TestGetPendingUGLeaves(TestCase):
    """Test get_pending_ug_leaves() selector."""

    def setUp(self):
        self.user = User.objects.create_user(username='testug', password='pass')
        self.extra_info = ExtraInfo.objects.get(user=self.user)

    def test_returns_only_pending_leaves(self):
        """Only leaves with approved=False and rejected=False should be returned."""
        import datetime
        LeaveFormTable.objects.create(
            student_name='Test',
            roll_no=self.extra_info,
            date_from=datetime.date.today(),
            date_to=datetime.date.today(),
            date_of_application=datetime.date.today(),
            address='addr',
            purpose='purpose',
            leave_type='Casual',
            approved=False,
            rejected=False,
            hod='hoduser',
        )
        LeaveFormTable.objects.create(
            student_name='Test2',
            roll_no=self.extra_info,
            date_from=datetime.date.today(),
            date_to=datetime.date.today(),
            date_of_application=datetime.date.today(),
            address='addr',
            purpose='purpose',
            leave_type='Medical',
            approved=True,
            rejected=False,
            hod='hoduser',
        )
        qs = get_pending_ug_leaves()
        self.assertEqual(qs.count(), 1)
        self.assertFalse(qs.first().approved)
        self.assertFalse(qs.first().rejected)

    def test_empty_when_no_pending(self):
        """Should return empty queryset when no pending leaves exist."""
        qs = get_pending_ug_leaves()
        self.assertEqual(qs.count(), 0)


class TestGetPendingPGLeaves(TestCase):
    """Test get_pending_pg_leaves() selector."""

    def test_empty_when_no_pending(self):
        """Should return empty queryset when no pending PG leaves exist."""
        qs = get_pending_pg_leaves()
        self.assertEqual(qs.count(), 0)


class TestGetPendingBonafide(TestCase):
    """Test get_pending_bonafide() selector."""

    def test_empty_when_no_pending(self):
        """Should return empty queryset when no pending bonafide requests exist."""
        qs = get_pending_bonafide()
        self.assertEqual(qs.count(), 0)
