import time
from domain.messages import ProcessResult, UserMessage
from domain.state import DialogueState


class DialogueEngine:
    def __init__(self):
        pass

    def process_message(
        self,
        dialogue_state: DialogueState,
        user_message: UserMessage
    ) -> ProcessResult:
        # 1. 处理 session
        self._prepare_session(dialogue_state)

    def _prepare_session(self, dialogue_state: DialogueState) -> None:
        current_session = dialogue_state.get_current_session()
        if current_session is None:
            # 当前没有 session，则创建一个
            dialogue_state.start_session()
            return
        else:
            # 当前有 session，则检查是否需要关闭
            now = time.time()
            if now - current_session.last_activity_at > 60 * 60:
                # 如果 session 已经超过 1 小时没有活动，则关闭
                dialogue_state.close_session()
                dialogue_state.reset_running_state()
                dialogue_state.start_session()
            else:
                # 如果 session 活动时间在 1 小时以内，则更新活动时间
                current_session.last_activity_at = now
        return