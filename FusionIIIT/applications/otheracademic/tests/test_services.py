from unittest.mock import patch, MagicMock
from django.test import TestCase
from django.contrib.auth.models import User

from applications.globals.models import ExtraInfo, HoldsDesignation, Designation
from ..services import submit_ug_leave_service, submit_pg_leave_service, submit_bonafide_service
from ..models import LeaveFormTable, LeavePG, BonafideFormTableUpdated


class TestSubmitUGLeaveService(TestCase):


    def setUp(self):
        self.student = User.objects.create_user(
            username='student1', password='pass', first_name='John', last_name='Doe'
        )
        self.hod = User.objects.create_user(username='hod1', password='pass')

    @patch('applications.otheracademic.services.otheracademic_notif')
    @patch('applications.otheracademic.services.create_file')
    @patch('applications.otheracademic.services._get_user_designation')
    def test_creates_leave_record(self, mock_designation, mock_create_file, mock_notif):
        """submit_ug_leave_service should create exactly one LeaveFormTable record."""
        mock_designation.return_value = MagicMock()
        mock_create_file.return_value = 1

        import datetime
        data = {
            'hod_credential': self.hod.username,
            'date_from': datetime.date.today(),
            'date_to': datetime.date.today(),
            'leave_type': 'Casual',
            'address': 'Home',
            'purpose': 'Rest',
        }

        leave = submit_ug_leave_service(self.student, data, file=None)

        self.assertIsNotNone(leave)
        self.assertEqual(LeaveFormTable.objects.count(), 1)
        self.assertFalse(leave.approved)
        self.assertFalse(leave.rejected)

    @patch('applications.otheracademic.services.otheracademic_notif')
    @patch('applications.otheracademic.services.create_file')
    @patch('applications.otheracademic.services._get_user_designation')
    def test_notifies_hod(self, mock_designation, mock_create_file, mock_notif):
        """submit_ug_leave_service should trigger exactly one HOD notification."""
        mock_designation.return_value = MagicMock()
        mock_create_file.return_value = 1

        import datetime
        data = {
            'hod_credential': self.hod.username,
            'date_from': datetime.date.today(),
            'date_to': datetime.date.today(),
            'leave_type': 'Casual',
            'address': 'Home',
            'purpose': 'Rest',
        }

        submit_ug_leave_service(self.student, data, file=None)

        mock_notif.assert_called_once()
        args = mock_notif.call_args[0]
        self.assertEqual(args[2], 'ug_leave_hod')

    def test_raises_for_invalid_hod(self):
        """Should raise User.DoesNotExist when hod_credential is not a real user."""
        data = {'hod_credential': 'nonexistent_hod'}
        with self.assertRaises(User.DoesNotExist):
            submit_ug_leave_service(self.student, data, file=None)


class TestSubmitPGLeaveService(TestCase):
    """Test submit_pg_leave_service()."""

    def setUp(self):
        self.student = User.objects.create_user(
            username='pgstudent1', password='pass', first_name='Jane', last_name='Smith'
        )
        self.ta = User.objects.create_user(username='ta1', password='pass')

    def test_raises_for_invalid_ta(self):
        """Should raise User.DoesNotExist when ta_supervisor is not a real user."""
        data = {'ta_supervisor': 'bad_ta', 'thesis_credential': 'bad_thesis', 'hod_credential': 'bad_hod'}
        with self.assertRaises(User.DoesNotExist):
            submit_pg_leave_service(self.student, data, file=None)
