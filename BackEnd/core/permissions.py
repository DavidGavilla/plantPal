"""
Permission classes shared by every app.

Use permissions for rules about *who may do an action* (roles, account state),
for example "only admins can delete" or "the email must be verified".

For "users only see the plants they are members of" use
membership.access.PlantAccessMixin instead: it also filters lists and answers
404 for other users' objects, while an object permission alone answers 403
(revealing that the object exists) and does not filter lists.

A permission is a class with one or both of these methods, returning True/False:
    has_permission(self, request, view)              -> checked on every request
    has_object_permission(self, request, view, obj)  -> checked for one object
                                                        (retrieve/update/delete)
"""
