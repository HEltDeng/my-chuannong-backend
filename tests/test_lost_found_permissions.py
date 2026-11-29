"""Operators of other modules cannot manage legacy lost-and-found posts through the app API."""
import secrets
import unittest
from datetime import date

import test_campus_hub as fixtures


class LegacyLostFoundPermissionTest(unittest.TestCase):
    setUp = fixtures.CampusHubTest.setUp
    tearDown = fixtures.CampusHubTest.tearDown
    identity = fixtures.CampusHubTest.identity
    call = fixtures.CampusHubTest.call

    def create_post(self):
        payload = {
            'clientLocalId': 'permission-' + secrets.token_hex(6),
            'type': 'FOUND',
            'itemName': '合成测试物品',
            'category': 'OTHER',
            'location': '合成测试地点',
            'eventDate': date.today().isoformat(),
            'description': '仅用于权限测试',
        }
        status, body = self.call('POST', '/api/v1/lost-found', payload, self.owner)
        self.assertEqual(201, status, body)
        return body['data']['id']

    def test_other_module_operators_cannot_edit_or_delete(self):
        post_id = self.create_post()
        for role in ('SPORTS_OPERATOR', 'CONTENT_OPERATOR', 'GYM_OPERATOR'):
            with self.subTest(role=role):
                token = self.identity('ADMIN', role)
                status, _ = self.call('PATCH', f'/api/v1/lost-found/{post_id}', {'status': 'RETURNED'}, token)
                self.assertEqual(403, status)
                status, _ = self.call('DELETE', f'/api/v1/lost-found/{post_id}', token=token)
                self.assertEqual(403, status)
        self.assertEqual(403, self.call('DELETE', f'/api/v1/lost-found/{post_id}', token=self.other)[0])
        self.assertEqual(200, self.call('GET', f'/api/v1/lost-found/{post_id}', token=self.owner)[0])

    def test_owner_lost_found_operator_and_super_admin_keep_access(self):
        post_id = self.create_post()
        operator = self.identity('ADMIN', 'LOST_FOUND_OPERATOR')
        status, body = self.call('PATCH', f'/api/v1/lost-found/{post_id}', {'status': 'RETURNED'}, operator)
        self.assertEqual(200, status, body)
        self.assertEqual(200, self.call('DELETE', f'/api/v1/lost-found/{post_id}', token=self.admin)[0])
        own_post = self.create_post()
        self.assertEqual(200, self.call('DELETE', f'/api/v1/lost-found/{own_post}', token=self.owner)[0])


if __name__ == '__main__':
    unittest.main()
