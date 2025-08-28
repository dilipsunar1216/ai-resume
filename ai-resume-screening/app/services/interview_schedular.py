
import json
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import sqlite3

class InterviewScheduler:
    """Service for automated interview scheduling with calendar integration."""

    def __init__(self, db_manager):
        self.db = db_manager
        self.default_interview_duration = 60  # minutes
        self.business_hours = {
            'start': 9,  # 9 AM
            'end': 17,   # 5 PM
            'timezone': 'UTC'
        }
        self.working_days = [0, 1, 2, 3, 4]  # Monday to Friday
        self.buffer_time = 15  # minutes between interviews

    def schedule_interview(self, job_id: str, candidate_id: str, 
                          interviewer_ids: List[str], 
                          interview_type: str = 'video',
                          preferred_slots: Optional[List[datetime]] = None) -> Dict[str, Any]:
        """Schedule an interview for a candidate."""

        # Validate inputs
        if not self._validate_interview_request(job_id, candidate_id, interviewer_ids):
            return {
                'status': 'error',
                'message': 'Invalid interview request parameters'
            }

        # Find available slots
        available_slots = self._find_available_slots(
            interviewer_ids, 
            preferred_slots or self._generate_default_slots()
        )

        if not available_slots:
            return {
                'status': 'no_slots_available',
                'message': 'No available time slots found for all participants',
                'suggested_actions': [
                    'Expand interviewer pool',
                    'Consider different time preferences',
                    'Schedule for next week'
                ]
            }

        # Select best slot (earliest available)
        selected_slot = available_slots[0]

        # Create interview record
        interview_id = self._create_interview_record(
            job_id, candidate_id, interviewer_ids, interview_type, selected_slot
        )

        # Generate meeting details
        meeting_details = self._generate_meeting_details(interview_id, interview_type, selected_slot)

        # Send calendar invites
        calendar_result = self._send_calendar_invites(
            interview_id, selected_slot, interviewer_ids, candidate_id, meeting_details
        )

        # Update interview record with calendar details
        self._update_interview_calendar_info(interview_id, calendar_result)

        return {
            'status': 'scheduled',
            'interview_id': interview_id,
            'scheduled_datetime': selected_slot.isoformat(),
            'duration_minutes': self.default_interview_duration,
            'interview_type': interview_type,
            'meeting_details': meeting_details,
            'calendar_status': calendar_result['status'],
            'alternative_slots': [slot.isoformat() for slot in available_slots[1:6]]  # Next 5 alternatives
        }

    def reschedule_interview(self, interview_id: str, new_datetime: datetime, 
                           reason: str = '') -> Dict[str, Any]:
        """Reschedule an existing interview."""

        # Get interview details
        interview = self._get_interview(interview_id)
        if not interview:
            return {
                'status': 'error',
                'message': 'Interview not found'
            }

        # Check if new time is available
        interviewer_ids = json.loads(interview['interviewer_ids'])
        available_slots = self._find_available_slots(interviewer_ids, [new_datetime])

        if not available_slots:
            return {
                'status': 'slot_unavailable',
                'message': 'Requested time slot is not available for all participants'
            }

        # Update interview record
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE interviews 
            SET scheduled_datetime = ?, status = 'rescheduled', updated_at = CURRENT_TIMESTAMP,
                notes = COALESCE(notes, '') || ? 
            WHERE id = ?
        ''', (new_datetime.isoformat(), f"\nRescheduled: {reason}", interview_id))

        conn.commit()
        conn.close()

        # Update calendar invites
        meeting_details = self._generate_meeting_details(interview_id, interview['interview_type'], new_datetime)
        calendar_result = self._send_calendar_invites(
            interview_id, new_datetime, interviewer_ids, 
            interview['candidate_id'], meeting_details, is_update=True
        )

        return {
            'status': 'rescheduled',
            'interview_id': interview_id,
            'new_datetime': new_datetime.isoformat(),
            'calendar_status': calendar_result['status'],
            'meeting_details': meeting_details
        }

    def cancel_interview(self, interview_id: str, reason: str = '') -> Dict[str, Any]:
        """Cancel an interview."""

        interview = self._get_interview(interview_id)
        if not interview:
            return {
                'status': 'error',
                'message': 'Interview not found'
            }

        # Update interview status
        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            UPDATE interviews 
            SET status = 'cancelled', updated_at = CURRENT_TIMESTAMP,
                notes = COALESCE(notes, '') || ?
            WHERE id = ?
        ''', (f"\nCancelled: {reason}", interview_id))

        conn.commit()
        conn.close()

        # Cancel calendar events
        self._cancel_calendar_events(interview_id)

        return {
            'status': 'cancelled',
            'interview_id': interview_id,
            'cancellation_reason': reason
        }

    def get_interviewer_availability(self, interviewer_ids: List[str], 
                                   start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get availability for multiple interviewers."""

        availability = {}

        for interviewer_id in interviewer_ids:
            slots = self._get_interviewer_free_slots(interviewer_id, start_date, end_date)
            availability[interviewer_id] = {
                'free_slots': [slot.isoformat() for slot in slots],
                'busy_periods': self._get_interviewer_busy_periods(interviewer_id, start_date, end_date),
                'working_hours': self.business_hours
            }

        # Find common available slots
        common_slots = self._find_common_availability(interviewer_ids, start_date, end_date)

        return {
            'individual_availability': availability,
            'common_slots': [slot.isoformat() for slot in common_slots],
            'date_range': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            }
        }

    def send_interview_reminders(self, hours_before: int = 24) -> Dict[str, Any]:
        """Send reminders for upcoming interviews."""

        reminder_time = datetime.now() + timedelta(hours=hours_before)

        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get interviews that need reminders
        cursor.execute('''
            SELECT i.*, c.name as candidate_name, c.email as candidate_email,
                   j.title as job_title
            FROM interviews i
            JOIN candidates c ON i.candidate_id = c.id
            JOIN jobs j ON i.job_id = j.id
            WHERE i.scheduled_datetime BETWEEN ? AND ?
              AND i.status = 'scheduled'
              AND i.reminder_sent = 0
        ''', (datetime.now().isoformat(), reminder_time.isoformat()))

        interviews = cursor.fetchall()

        reminders_sent = 0
        for interview in interviews:
            # Send reminder (simulated)
            reminder_sent = self._send_interview_reminder(dict(interview))

            if reminder_sent:
                # Mark reminder as sent
                cursor.execute('''
                    UPDATE interviews SET reminder_sent = 1 WHERE id = ?
                ''', (interview['id'],))
                reminders_sent += 1

        conn.commit()
        conn.close()

        return {
            'reminders_sent': reminders_sent,
            'total_upcoming_interviews': len(interviews)
        }

    def _validate_interview_request(self, job_id: str, candidate_id: str, 
                                  interviewer_ids: List[str]) -> bool:
        """Validate interview scheduling request."""

        if not job_id or not candidate_id or not interviewer_ids:
            return False

        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Check if job exists and is active
        cursor.execute('SELECT status FROM jobs WHERE id = ?', (job_id,))
        job = cursor.fetchone()
        if not job or job['status'] != 'active':
            conn.close()
            return False

        # Check if candidate exists
        cursor.execute('SELECT id FROM candidates WHERE id = ?', (candidate_id,))
        candidate = cursor.fetchone()
        if not candidate:
            conn.close()
            return False

        # Check for existing interviews
        cursor.execute('''
            SELECT COUNT(*) as count FROM interviews 
            WHERE job_id = ? AND candidate_id = ? AND status IN ('scheduled', 'rescheduled')
        ''', (job_id, candidate_id))

        existing_count = cursor.fetchone()['count']
        conn.close()

        return existing_count == 0  # No existing scheduled interviews

    def _find_available_slots(self, interviewer_ids: List[str], 
                            preferred_slots: List[datetime]) -> List[datetime]:
        """Find available time slots for all interviewers."""

        available_slots = []

        for slot in preferred_slots:
            # Check if slot is during business hours
            if not self._is_business_hours(slot):
                continue

            # Check if all interviewers are available
            if self._are_interviewers_available(interviewer_ids, slot):
                available_slots.append(slot)

        return sorted(available_slots)

    def _generate_default_slots(self, days_ahead: int = 14) -> List[datetime]:
        """Generate default available time slots."""
        slots = []
        start_date = datetime.now() + timedelta(days=1)  # Start tomorrow

        for day in range(days_ahead):
            current_date = start_date + timedelta(days=day)

            # Skip weekends
            if current_date.weekday() not in self.working_days:
                continue

            # Generate hourly slots during business hours
            for hour in range(self.business_hours['start'], self.business_hours['end']):
                slot = current_date.replace(hour=hour, minute=0, second=0, microsecond=0)
                slots.append(slot)

        return slots

    def _is_business_hours(self, datetime_slot: datetime) -> bool:
        """Check if datetime is within business hours."""
        return (datetime_slot.weekday() in self.working_days and
                self.business_hours['start'] <= datetime_slot.hour < self.business_hours['end'])

    def _are_interviewers_available(self, interviewer_ids: List[str], 
                                  datetime_slot: datetime) -> bool:
        """Check if all interviewers are available at given time."""

        slot_start = datetime_slot
        slot_end = datetime_slot + timedelta(minutes=self.default_interview_duration)

        conn = self.db.get_connection()
        cursor = conn.cursor()

        for interviewer_id in interviewer_ids:
            # Check for existing interviews
            cursor.execute('''
                SELECT COUNT(*) as count FROM interviews 
                WHERE JSON_EXTRACT(interviewer_ids, '$') LIKE '%' || ? || '%'
                  AND status IN ('scheduled', 'rescheduled')
                  AND datetime(scheduled_datetime) < datetime(?)
                  AND datetime(scheduled_datetime, '+' || duration_minutes || ' minutes') > datetime(?)
            ''', (interviewer_id, slot_end.isoformat(), slot_start.isoformat()))

            conflict_count = cursor.fetchone()['count']
            if conflict_count > 0:
                conn.close()
                return False

        conn.close()
        return True

    def _create_interview_record(self, job_id: str, candidate_id: str, 
                               interviewer_ids: List[str], interview_type: str,
                               scheduled_datetime: datetime) -> str:
        """Create interview record in database."""

        interview_id = str(uuid.uuid4())

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            INSERT INTO interviews (
                id, job_id, candidate_id, interviewer_ids, interview_type,
                scheduled_datetime, duration_minutes, status
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            interview_id, job_id, candidate_id, json.dumps(interviewer_ids),
            interview_type, scheduled_datetime.isoformat(), 
            self.default_interview_duration, 'scheduled'
        ))

        conn.commit()
        conn.close()

        return interview_id

    def _generate_meeting_details(self, interview_id: str, interview_type: str, 
                                scheduled_datetime: datetime) -> Dict[str, Any]:
        """Generate meeting details including links and locations."""

        details = {
            'interview_id': interview_id,
            'type': interview_type,
            'datetime': scheduled_datetime.isoformat(),
            'duration': self.default_interview_duration
        }

        if interview_type == 'video':
            # Generate video meeting link (simulated)
            details.update({
                'meeting_link': f'https://meet.company.com/interview/{interview_id}',
                'meeting_id': interview_id[-8:],  # Last 8 characters
                'instructions': 'Please join the meeting 5 minutes early to test your audio/video'
            })

        elif interview_type == 'phone':
            # Generate phone interview details
            details.update({
                'phone_number': '+1-555-COMPANY',
                'conference_id': interview_id[-6:],  # Last 6 characters
                'instructions': 'Please call the provided number and enter the conference ID'
            })

        elif interview_type == 'in-person':
            # Add location details
            details.update({
                'location': 'Company Headquarters, Conference Room A',
                'address': '123 Business Ave, Suite 100, City, State 12345',
                'parking_info': 'Visitor parking available in front of building',
                'instructions': 'Please arrive 15 minutes early for check-in'
            })

        return details

    def _send_calendar_invites(self, interview_id: str, datetime_slot: datetime,
                             interviewer_ids: List[str], candidate_id: str,
                             meeting_details: Dict[str, Any], 
                             is_update: bool = False) -> Dict[str, Any]:
        """Send calendar invites to all participants."""

        # This would integrate with actual calendar APIs (Google Calendar, Outlook, etc.)
        # For now, we'll simulate the process

        invite_status = {
            'status': 'sent',
            'calendar_events': [],
            'errors': []
        }

        # Get participant emails
        participants = self._get_participant_emails(interviewer_ids + [candidate_id])

        for participant in participants:
            try:
                # Simulate calendar invite creation
                event_id = f"cal_event_{interview_id}_{participant['id']}"

                calendar_event = {
                    'event_id': event_id,
                    'participant_id': participant['id'],
                    'participant_email': participant['email'],
                    'status': 'sent',
                    'response_status': 'pending'
                }

                invite_status['calendar_events'].append(calendar_event)

            except Exception as e:
                invite_status['errors'].append({
                    'participant_id': participant['id'],
                    'error': str(e)
                })

        # Update overall status
        if invite_status['errors']:
            invite_status['status'] = 'partial_success'

        return invite_status

    def _update_interview_calendar_info(self, interview_id: str, 
                                      calendar_result: Dict[str, Any]) -> None:
        """Update interview record with calendar information."""

        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Store calendar event IDs
        event_ids = [event['event_id'] for event in calendar_result.get('calendar_events', [])]

        cursor.execute('''
            UPDATE interviews 
            SET calendar_event_id = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (json.dumps(event_ids), interview_id))

        conn.commit()
        conn.close()

    def _get_interview(self, interview_id: str) -> Optional[Dict[str, Any]]:
        """Get interview details by ID."""

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('SELECT * FROM interviews WHERE id = ?', (interview_id,))
        result = cursor.fetchone()

        conn.close()

        if result:
            return dict(result)
        return None

    def _get_participant_emails(self, participant_ids: List[str]) -> List[Dict[str, str]]:
        """Get email addresses for participants."""

        conn = self.db.get_connection()
        cursor = conn.cursor()

        participants = []

        for participant_id in participant_ids:
            cursor.execute('SELECT id, email FROM candidates WHERE id = ?', (participant_id,))
            result = cursor.fetchone()

            if result:
                participants.append({
                    'id': result['id'],
                    'email': result['email']
                })

        conn.close()
        return participants

    def _get_interviewer_free_slots(self, interviewer_id: str, 
                                  start_date: datetime, end_date: datetime) -> List[datetime]:
        """Get free time slots for an interviewer."""

        # Generate all possible slots in the date range
        all_slots = []
        current = start_date

        while current <= end_date:
            if self._is_business_hours(current):
                all_slots.append(current)
            current += timedelta(hours=1)

        # Remove busy slots
        free_slots = []
        for slot in all_slots:
            if self._are_interviewers_available([interviewer_id], slot):
                free_slots.append(slot)

        return free_slots

    def _get_interviewer_busy_periods(self, interviewer_id: str,
                                    start_date: datetime, end_date: datetime) -> List[Dict[str, str]]:
        """Get busy periods for an interviewer."""

        conn = self.db.get_connection()
        cursor = conn.cursor()

        cursor.execute('''
            SELECT scheduled_datetime, duration_minutes
            FROM interviews
            WHERE JSON_EXTRACT(interviewer_ids, '$') LIKE '%' || ? || '%'
              AND status IN ('scheduled', 'rescheduled')
              AND datetime(scheduled_datetime) BETWEEN datetime(?) AND datetime(?)
        ''', (interviewer_id, start_date.isoformat(), end_date.isoformat()))

        busy_periods = []
        for row in cursor.fetchall():
            start_time = datetime.fromisoformat(row['scheduled_datetime'])
            end_time = start_time + timedelta(minutes=row['duration_minutes'])

            busy_periods.append({
                'start': start_time.isoformat(),
                'end': end_time.isoformat()
            })

        conn.close()
        return busy_periods

    def _find_common_availability(self, interviewer_ids: List[str],
                                start_date: datetime, end_date: datetime) -> List[datetime]:
        """Find time slots when all interviewers are available."""

        # Get availability for each interviewer
        all_availability = []
        for interviewer_id in interviewer_ids:
            availability = self._get_interviewer_free_slots(interviewer_id, start_date, end_date)
            all_availability.append(set(availability))

        # Find intersection of all availability
        if all_availability:
            common_slots = set.intersection(*all_availability)
            return sorted(list(common_slots))

        return []

    def _send_interview_reminder(self, interview: Dict[str, Any]) -> bool:
        """Send interview reminder (simulated)."""

        # In a real system, this would send actual emails/notifications
        reminder_data = {
            'interview_id': interview['id'],
            'candidate_name': interview['candidate_name'],
            'candidate_email': interview['candidate_email'],
            'job_title': interview['job_title'],
            'scheduled_datetime': interview['scheduled_datetime'],
            'interview_type': interview['interview_type']
        }

        # Simulate successful reminder sending
        print(f"Reminder sent for interview {interview['id']}")
        return True

    def _cancel_calendar_events(self, interview_id: str) -> None:
        """Cancel calendar events for an interview."""

        # In a real system, this would cancel actual calendar events
        print(f"Calendar events cancelled for interview {interview_id}")

    def get_interview_analytics(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Get analytics for interview scheduling performance."""

        conn = self.db.get_connection()
        cursor = conn.cursor()

        # Get interview statistics
        cursor.execute('''
            SELECT 
                COUNT(*) as total_interviews,
                COUNT(CASE WHEN status = 'scheduled' THEN 1 END) as scheduled,
                COUNT(CASE WHEN status = 'completed' THEN 1 END) as completed,
                COUNT(CASE WHEN status = 'cancelled' THEN 1 END) as cancelled,
                COUNT(CASE WHEN status = 'rescheduled' THEN 1 END) as rescheduled,
                AVG(CASE WHEN status = 'completed' AND rating IS NOT NULL THEN rating END) as avg_rating
            FROM interviews
            WHERE datetime(created_at) BETWEEN datetime(?) AND datetime(?)
        ''', (start_date.isoformat(), end_date.isoformat()))

        stats = dict(cursor.fetchone())

        # Get interview types breakdown
        cursor.execute('''
            SELECT interview_type, COUNT(*) as count
            FROM interviews
            WHERE datetime(created_at) BETWEEN datetime(?) AND datetime(?)
            GROUP BY interview_type
        ''', (start_date.isoformat(), end_date.isoformat()))

        interview_types = {row['interview_type']: row['count'] for row in cursor.fetchall()}

        conn.close()

        # Calculate scheduling efficiency
        total = stats['total_interviews'] or 1
        scheduling_efficiency = {
            'completion_rate': (stats['completed'] / total) * 100,
            'cancellation_rate': (stats['cancelled'] / total) * 100,
            'reschedule_rate': (stats['rescheduled'] / total) * 100
        }

        return {
            'date_range': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            },
            'interview_statistics': stats,
            'interview_types': interview_types,
            'scheduling_efficiency': scheduling_efficiency,
            'average_rating': round(stats['avg_rating'] or 0, 2)
        }


# Test the interview scheduler
if __name__ == "__main__":
    print("Interview scheduling service created successfully!")
