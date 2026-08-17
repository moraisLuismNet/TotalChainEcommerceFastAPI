CATEGORIES = [
    {"Id": "cat1", "Name": "FIRST CATEGORY", "Description": "Electronic devices and accessories", "IsActive": True},
    {"Id": "cat2", "Name": "SECOND CATEGORY", "Description": "Apparel and fashion items", "IsActive": True},
]

SUB_CATEGORIES = [
    {"Id": "sub1", "Name": "FIRST SUBCATEGORY", "Description": "Mobile phones", "CategoryId": "cat1", "IsActive": True},
    {"Id": "sub2", "Name": "SECOND SUBCATEGORY", "Description": "Portable computers", "CategoryId": "cat1", "IsActive": True},
    {"Id": "sub3", "Name": "THIRD SUBCATEGORY", "Description": "Clothing for men", "CategoryId": "cat2", "IsActive": True},
]

REFERENCES = [
    {"Id": "ref1", "Name": "FIRST REFERENCE", "Description": "Apple smartphones", "SubCategoryId": "sub1", "IsActive": True},
    {"Id": "ref2", "Name": "SECOND REFERENCE", "Description": "Samsung smartphones", "SubCategoryId": "sub1", "IsActive": True},
    {"Id": "ref3", "Name": "THIRD REFERENCE", "Description": "Lenovo laptops", "SubCategoryId": "sub2", "IsActive": True},
]

PRODUCTS = [
    {
        "Id": "prod1",
        "Code": "IPH15P",
        "Name": "FIRST PRODUCT",
        "Description": "Apple iPhone 15 Pro 256GB",
        "ReferenceId": "ref1",
        "UnitPrice": 1099.99,
        "CostPrice": 899.99,
        "MinStock": 5,
        "IsActive": True,
        "ImageProduct": "https://imgur.com/httwRAh.png",
    },
    {
        "Id": "prod2",
        "Code": "SGS24",
        "Name": "SECOND PRODUCT",
        "Description": "Samsung Galaxy S24 128GB",
        "ReferenceId": "ref2",
        "UnitPrice": 799.99,
        "CostPrice": 649.99,
        "MinStock": 5,
        "IsActive": True,
        "ImageProduct": "https://imgur.com/VOdqZx6.png",
    },
    {
        "Id": "prod3",
        "Code": "LT14G",
        "Name": "THIRD PRODUCT",
        "Description": "Lenovo ThinkPad X1 Carbon Gen 11",
        "ReferenceId": "ref3",
        "UnitPrice": 1599.99,
        "CostPrice": 1299.99,
        "MinStock": 3,
        "IsActive": True,
        "ImageProduct": "https://imgur.com/143j93g.png",
    },
]

STOCKS = [
    {"Id": "stk1", "ProductId": "prod1", "Quantity": 10, "Warehouse": "Main", "CreatedBy": "seed"},
    {"Id": "stk2", "ProductId": "prod2", "Quantity": 20, "Warehouse": "Main", "CreatedBy": "seed"},
    {"Id": "stk3", "ProductId": "prod3", "Quantity": 25, "Warehouse": "Main", "CreatedBy": "seed"},
]

ADMIN_USER = {
    "Email": "luis@mail.com",
    "Name": "Admin",
    "Password": "123456",
    "Role": "Admin",
    "Address": "Admin Address",
    "PhoneNumber": "650841201",
}

DEMO_USER = {
    "Email": "user@mail.com",
    "Name": "Demo User",
    "Password": "123456",
    "Role": "User",
    "Address": "User Address",
    "PhoneNumber": "650000000",
}