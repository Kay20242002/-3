class Calculation:
    @staticmethod
    def get_quantity_for_product(product_type: int, material_type: int, count: int, width: float, length: float) -> int:


        raw_area = width * length

        if material_type == 1:
            defect_rate = 0.01
        elif material_type == 2:
            defect_rate = 0.02
        else:
            defect_rate = 0.10

        area_with_defect = raw_area / (1.0 - defect_rate)

        total_area = area_with_defect * count
        import math
        result = math.ceil(total_area)

        return result


# Пример использования (для проверки):
if __name__ == "__main__":
    calc = Calculation()

    # Пример: 10 столов из дерева, ширина 0.8м, длина 1.2м
    # 0.8 * 1.2 = 0.96 кв.м чистого. С браком (1%) = 0.9697. На 10 шт = 9.697 -> ceil = 10
    res = calc.get_quantity_for_product(1, 1, 10, 0.8, 1.2)
    print(f"Необходимое количество материала: {res}")