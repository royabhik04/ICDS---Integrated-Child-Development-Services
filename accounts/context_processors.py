def user_role_context(request):
    """Context processor exposing role helper flags and operational jurisdiction to templates."""
    if not request.user.is_authenticated:
        return {'is_portal_user': False}

    user = request.user
    return {
        'is_portal_user': True,
        'current_user': user,
        'user_role': user.role,
        'user_role_label': user.get_role_display(),
        'user_jurisdiction': user.jurisdiction_display,
        'is_super_admin': user.is_super_admin,
        'is_state_admin': user.is_state_admin,
        'is_district_officer': user.is_district_officer,
        'is_cdpo': user.is_cdpo,
        'is_supervisor': user.is_supervisor,
        'is_aww': user.is_aww,
        'is_awh': user.is_awh,
    }
