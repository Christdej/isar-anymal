import logging

import pytest
from pytest_mock import MockerFixture

from isar_anymal.robot.api.anymal_api.models import (
    PoseAtTimeDto,
    PoseDto,
    StateEventDto,
)
from isar_anymal.robot.api.anymal_api.server_sent_event_handlers.pose_handler import (
    PoseHandler,
)


@pytest.fixture
def pose_handler(mocker: MockerFixture) -> PoseHandler:
    mocker.patch.object(PoseHandler, "register_update_pose_callback")
    return PoseHandler()


@pytest.mark.parametrize(
    "pose",
    [None, PoseAtTimeDto(timestamp="1", pose=None)],
    ids=["missing_pose", "missing_inner_pose"],
)
def test_state_event_without_pose_is_ignored(
    pose_handler: PoseHandler,
    pose: PoseAtTimeDto | None,
    caplog: pytest.LogCaptureFixture,
) -> None:
    pose_handler.update_pose_callback(StateEventDto(timestamp="1", pose=pose))

    assert pose_handler.pose is None
    assert pose_handler.timestamp is None
    assert not [r for r in caplog.records if r.levelno >= logging.WARNING]


def test_state_event_with_pose_updates_pose_and_timestamp(
    pose_handler: PoseHandler,
) -> None:
    event = StateEventDto.model_validate(
        {
            "timestamp": "42",
            "pose": {
                "pose": {
                    "value": {
                        "position": {"x": 1.0, "y": 2.0, "z": 3.0},
                        "orientation": {"qx": 0.0, "qy": 0.0, "qz": 0.0, "qw": 1.0},
                    }
                }
            },
        }
    )
    assert isinstance(event.pose.pose, PoseDto)

    pose_handler.update_pose_callback(event)

    assert pose_handler.pose is not None
    assert pose_handler.timestamp == "42"
