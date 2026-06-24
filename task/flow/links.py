from typing import Annotated, Literal

from pydantic import BaseModel, Field


class FlowStepLink(BaseModel):
    target: str | None

class StaticLink(FlowStepLink):
    kind: Literal['static'] = 'static'

class ConditionalLink(FlowStepLink):
    kind: Literal['conditional'] = 'conditional'
    condition: str

class FallbackLink(FlowStepLink):
    kind: Literal['fallback'] = 'fallback'

FlowStepLinkUnion = Annotated[
    StaticLink | ConditionalLink | FallbackLink,
    Field(discriminator='kind'),
]