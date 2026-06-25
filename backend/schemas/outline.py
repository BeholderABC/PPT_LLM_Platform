from typing import List
from pydantic import BaseModel, Field

class Slide(BaseModel):
    title: str = Field(...)
    content: List[str] = Field(default_factory=list)

class Section(BaseModel):
    title: str = Field(...)
    slides: List[Slide] = Field(default_factory=list)

class Outline(BaseModel):
    title: str = Field(...)
    sections: List[Section] = Field(default_factory=list)