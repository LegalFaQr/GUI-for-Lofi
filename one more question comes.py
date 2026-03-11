"""Take a number as a input and tell if the number is a three digit number."""

num = int(input("Enter a number: "))
if 100 <= num <= 999:
    print(f"{num} is a three digit number.")   
else:
    print(f"{num} is not a three digit number.")