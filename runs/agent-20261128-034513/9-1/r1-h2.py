import sys
if hasattr(sys, "set_int_max_str_digits"): sys.set_int_max_str_digits(0)
print(1)
print(10**5000)
