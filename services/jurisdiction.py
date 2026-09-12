"""
Jurisdiction Scoping Service for Role-Based Row-Level Access Control (RBAC).

Enforces data isolation across 7 administrative tiers:
Super Admin -> State Admin -> District Officer -> CDPO -> Supervisor -> AWW -> AWH
"""

from django.db.models import Q


def get_user_jurisdiction_q(user, prefix=''):
    """
    Constructs a Django Q object representing the geographic & administrative
    filtering required for the given user's role and assigned jurisdiction.
    
    :param user: The authenticated accounts.User instance.
    :param prefix: Field lookup prefix to reach the AnganwadiCentre (e.g. 'centre__' or 'beneficiary__centre__')
    :return: django.db.models.Q object.
    """
    if not user or not user.is_authenticated:
        return Q(pk__in=[])

    if user.is_super_admin:
        return Q()

    role = user.role

    # Centre-level scope (AWW, AWH)
    if role in [user.ROLE_AWW, user.ROLE_AWH]:
        if user.centre_id:
            lookup = f"{prefix}id" if not prefix or prefix.endswith('__') and prefix == 'centre__' else (
                f"{prefix}centre_id" if not prefix.endswith('centre__') and not prefix.endswith('id') else f"{prefix}"
            )
            # Normalize lookup
            if prefix == '':
                return Q(id=user.centre_id) if hasattr(user.centre, 'sector') else Q(centre_id=user.centre_id)
            elif prefix == 'centre__':
                return Q(centre_id=user.centre_id)
            else:
                return Q(**{f"{prefix}centre_id": user.centre_id})
        return Q(pk__in=[])

    # Sector-level scope (Supervisor)
    if role == user.ROLE_SUPERVISOR:
        if user.sector_id:
            if prefix == '':
                return Q(sector_id=user.sector_id)
            elif prefix == 'centre__':
                return Q(centre__sector_id=user.sector_id)
            else:
                return Q(**{f"{prefix}centre__sector_id": user.sector_id})
        return Q(pk__in=[])

    # Block-level scope (CDPO)
    if role == user.ROLE_CDPO:
        if user.block_id:
            if prefix == '':
                return Q(sector__block_id=user.block_id)
            elif prefix == 'centre__':
                return Q(centre__sector__block_id=user.block_id)
            else:
                return Q(**{f"{prefix}centre__sector__block_id": user.block_id})
        return Q(pk__in=[])

    # District-level scope (District Officer / DPO)
    if role == user.ROLE_DISTRICT_OFFICER:
        if user.district_id:
            if prefix == '':
                return Q(sector__block__district_id=user.district_id)
            elif prefix == 'centre__':
                return Q(centre__sector__block__district_id=user.district_id)
            else:
                return Q(**{f"{prefix}centre__sector__block__district_id": user.district_id})
        return Q(pk__in=[])

    # State-level scope (State Admin)
    if role == user.ROLE_STATE_ADMIN:
        if user.state_id:
            if prefix == '':
                return Q(sector__block__district__state_id=user.state_id)
            elif prefix == 'centre__':
                return Q(centre__sector__block__district__state_id=user.state_id)
            else:
                return Q(**{f"{prefix}centre__sector__block__district__state_id": user.state_id})
        return Q(pk__in=[])

    return Q(pk__in=[])


def scope_queryset_by_centre(queryset, user, centre_path='centre'):
    """
    Applies row-level jurisdiction filtering to any model linked to AnganwadiCentre.
    
    :param queryset: Django QuerySet to filter.
    :param user: The current authenticated User.
    :param centre_path: Path to the AnganwadiCentre foreign key on the model (e.g. 'centre', 'beneficiary__centre', or 'id' for AnganwadiCentre model itself).
    :return: Filtered QuerySet.
    """
    if not user.is_authenticated:
        return queryset.none()

    if user.is_super_admin:
        return queryset

    role = user.role
    is_direct_centre = centre_path in ['id', '', None]
    prefix = "" if is_direct_centre else f"{centre_path}__"

    # Centre-level scope (AWW, AWH)
    if role in [user.ROLE_AWW, user.ROLE_AWH]:
        if user.centre_id:
            if is_direct_centre:
                return queryset.filter(id=user.centre_id)
            return queryset.filter(**{f"{centre_path}_id": user.centre_id})
        return queryset.none()

    # Sector-level scope (Supervisor)
    if role == user.ROLE_SUPERVISOR:
        if user.sector_id:
            return queryset.filter(**{f"{prefix}sector_id": user.sector_id})
        return queryset.none()

    # Block-level scope (CDPO)
    if role == user.ROLE_CDPO:
        if user.block_id:
            return queryset.filter(**{f"{prefix}sector__block_id": user.block_id})
        return queryset.none()

    # District-level scope (District Officer)
    if role == user.ROLE_DISTRICT_OFFICER:
        if user.district_id:
            return queryset.filter(**{f"{prefix}sector__block__district_id": user.district_id})
        return queryset.none()

    # State-level scope (State Admin)
    if role == user.ROLE_STATE_ADMIN:
        if user.state_id:
            return queryset.filter(**{f"{prefix}sector__block__district__state_id": user.state_id})
        return queryset.none()

    return queryset.none()


def can_access_centre(user, centre):
    """Checks whether the given user has permission to view or edit the specified centre."""
    if not user.is_authenticated or not centre:
        return False
    if user.is_super_admin:
        return True
    if user.role in [user.ROLE_AWW, user.ROLE_AWH]:
        return user.centre_id == centre.id
    if user.role == user.ROLE_SUPERVISOR:
        return user.sector_id == centre.sector_id
    if user.role == user.ROLE_CDPO:
        return user.block_id == centre.sector.block_id
    if user.role == user.ROLE_DISTRICT_OFFICER:
        return user.district_id == centre.sector.block.district_id
    if user.role == user.ROLE_STATE_ADMIN:
        return user.state_id == centre.sector.block.district.state_id
    return False
