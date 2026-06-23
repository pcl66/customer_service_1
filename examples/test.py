class A:
    def __init__(self, name_dict, age):
        self.name_dict = name_dict
        self.age = age

a = A(name_dict={"name": "张三"}, age=18)
print(a.name_dict)
print(a.age)
b = a
print(id(b), "老地址")
print(id(a), "老地址")
a = {
    "xx": 123
}
print(b.name_dict)
print(a)
print(id(b), "老地址，地址没变")
print(id(a), "新地址")