"""RC2 分区与实际成员引用回归；只修改隔离夹具。"""
import copy
import unittest
import test_api_v2 as api


class BackendRC2Tests(unittest.TestCase):
    setUpClass = classmethod(api.ApiV2Tests.setUpClass.__func__)
    tearDownClass = classmethod(api.ApiV2Tests.tearDownClass.__func__)
    setUp = api.ApiV2Tests.setUp
    save = api.ApiV2Tests.save
    request = api.ApiV2Tests.request
    payload = api.ApiV2Tests.payload

    def assert_unavailable(self, path):
        self.assertEqual(self.payload(path, 500), {
            "error": {"code": "internal_error", "message": "信息暂时不可用。"}
        })
        status, headers, body = self.request(path, "HEAD")
        self.assertEqual(status, 500)
        self.assertEqual(body, b"")
        self.assertGreater(int(headers["Content-Length"]), 0)

    def test_project_damage_does_not_break_members_or_workflow(self):
        del self.data["projects"][0]["summary"]
        self.save(self.data)
        self.assert_unavailable("/api/projects")
        self.assertEqual(self.payload("/api/members"), {"members": self.data["members"]})
        for member in self.data["members"]:
            self.assertEqual(self.payload("/api/members/" + member["id"]), {"member": member})
        self.assertEqual(self.payload("/api/workflow"), {"workflow": self.data["workflow"]})

    def test_workflow_damage_is_isolated(self):
        del self.data["workflow"][0]["participants"]
        self.save(self.data)
        self.assert_unavailable("/api/workflow")
        self.assertEqual(self.payload("/api/members"), {"members": self.data["members"]})
        self.assertEqual(self.payload("/api/projects"), {"projects": self.data["projects"]})

    def test_member_content_damage_does_not_break_other_sections(self):
        del self.data["members"][0]["avatarAlt"]
        self.save(self.data)
        self.assert_unavailable("/api/members")
        self.assert_unavailable("/api/members/haihai-lead")
        self.assertEqual(self.payload("/api/workflow"), {"workflow": self.data["workflow"]})
        self.assertEqual(self.payload("/api/projects"), {"projects": self.data["projects"]})

    def test_removed_qa_rejects_dangling_collaborations_and_participants(self):
        self.data["members"] = [member for member in self.data["members"] if member["id"] != "haihai-qa"]
        self.save(self.data)
        self.assert_unavailable("/api/members")
        self.assert_unavailable("/api/members/haihai-lead")
        self.assert_unavailable("/api/workflow")
        self.assertEqual(self.payload("/api/projects"), {"projects": self.data["projects"]})
        self.assertEqual(self.request("/api/team")[0], 200)

    def test_repaired_references_recover_without_restart(self):
        self.data["members"] = [member for member in self.data["members"] if member["id"] != "haihai-qa"]
        self.save(self.data)
        self.assert_unavailable("/api/members")
        for member in self.data["members"]:
            member["collaborations"] = [relation for relation in member["collaborations"] if relation["memberId"] != "haihai-qa"]
        for step in self.data["workflow"]:
            step["participants"] = [member_id for member_id in step["participants"] if member_id != "haihai-qa"]
        self.data["workflow"] = [step for step in self.data["workflow"] if step["participants"]]
        self.save(self.data)
        self.assertEqual(self.payload("/api/members"), {"members": self.data["members"]})
        self.assertEqual(self.payload("/api/workflow"), {"workflow": self.data["workflow"]})
        self.assertEqual(self.payload("/api/members/haihai-qa", 404)["error"]["code"], "member_not_found")

    def test_unknown_and_duplicate_identities_do_not_break_projects(self):
        original = copy.deepcopy(self.data)
        for identity in (None, "nobody", "haihai-product"):
            with self.subTest(identity=identity):
                self.data = copy.deepcopy(original)
                self.data["members"][0]["id"] = identity
                self.save(self.data)
                self.assert_unavailable("/api/members")
                self.assert_unavailable("/api/workflow")
                self.assertEqual(self.payload("/api/projects"), {"projects": self.data["projects"]})

    def test_empty_members_rejects_workflow_references(self):
        self.data["members"] = []
        self.save(self.data)
        self.assertEqual(self.payload("/api/members"), {"members": []})
        self.assert_unavailable("/api/workflow")
        self.assertEqual(self.payload("/api/projects"), {"projects": self.data["projects"]})

    def test_empty_three_lists_are_valid(self):
        self.save({"members": [], "workflow": [], "projects": []})
        for key in ("members", "workflow", "projects"):
            self.assertEqual(self.payload("/api/" + key), {key: []})
        self.assertEqual(self.payload("/api/members/haihai-qa", 404)["error"]["code"], "member_not_found")


if __name__ == "__main__":
    unittest.main(verbosity=2)
