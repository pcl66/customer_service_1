from enum import Enum

from pydantic import BaseModel


class A(str, Enum):
    text = "text"
    object = "object"

class Stu(BaseModel):
    name_text_enum: A

print(A.text == "text")
print(A.text)
print(A.text.value)
print(A.object.value)
print(A.text.value == "text")

stu = Stu(name_text_enum=A.text)
print(stu.name_text_enum.object.value)
print(stu.name_text_enum.value)
print(stu.name_text_enum.value == "text")