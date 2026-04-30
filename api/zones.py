from typing import List, Optional

from fastapi import APIRouter, Depends, Query

from api.dependencies import get_current_user, get_zone_repo
from controllers.interfaces import AbstractZoneRepository
from controllers.zone_controller import ZoneController
from models.user import UserOut
from models.zone import ZoneOut, ZoneType
from shared.responses import ErrorResponse, SuccessResponse

router = APIRouter()

_auth_responses = {
    401: {"model": ErrorResponse, "description": "Missing or invalid token"},
    403: {"model": ErrorResponse, "description": "Not authenticated"},
}


@router.get("", response_model=SuccessResponse[List[ZoneOut]], responses=_auth_responses)
def list_zones(
    zone_type: Optional[ZoneType] = Query(None),
    min_capacity: Optional[int] = Query(None, ge=1),
    zone_repo: AbstractZoneRepository = Depends(get_zone_repo),
    _: UserOut = Depends(get_current_user),
):
    zones = ZoneController(zone_repo).list_zones(zone_type=zone_type, min_capacity=min_capacity)
    return SuccessResponse(data=zones)


@router.get(
    "/{zone_id}",
    response_model=SuccessResponse[ZoneOut],
    responses={
        **_auth_responses,
        404: {"model": ErrorResponse, "description": "Zone not found"},
    },
)
def get_zone(
    zone_id: int,
    zone_repo: AbstractZoneRepository = Depends(get_zone_repo),
    _: UserOut = Depends(get_current_user),
):
    zone = ZoneController(zone_repo).get_zone(zone_id)
    return SuccessResponse(data=zone)
