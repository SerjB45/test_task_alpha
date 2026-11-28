def get_sequence_of_number(n: int) -> str:
    '''Функция возвращает n первых элементов последовательности 1223334444...,
    где каждый элемент повторяется столько раз, чему он равен.'''
    return ''.join(str(i) * i for i in range(1, n + 1))


def read_number() -> int:
    while True:
        try:
            n = int(input("Введите число элементов последовательности: "))
        except (ValueError, TypeError):
            print("Введите целое число.")
            continue
        if n <= 0:
            print("Введите положительное число.")
            continue
        return n


if __name__ == "__main__":
    n = read_number()
    result = get_sequence_of_number(n)
    print(result)
