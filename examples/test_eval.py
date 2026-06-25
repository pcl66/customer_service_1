condition = "slots.get('product_id')"
result = eval(condition, {}, {"slots": {"product_id": "123456"}})
print(result)