```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Гипотеза 2: RE при n=0 из-за попытки считать вторую строку при EOF
    # construction: вход, содержащий только строку "0", без второй строки
    n = 0
    data = f"{n}\n"
    
    # Проверка на соответствие ограничениям (в условии не указан байтовый лимит, но проверим разумный)
    assert len(data.encode()) <= 1024, "Слишком большой тест"
    
    print(data.rstrip('\n'))

if __name__ == "__main__":
    main()
```