import pandas as pd
from program_math.norm_indicator import NormalizedIndicator
from program_math.utils.parse import format_population_data
from program_math.base_indicator import BaseIndicator
from program_math.integral_indicator import IntegralIndicator
from program_math.weight_indicator import WeightedIndicator

population = pd.read_excel('src/data/Demography.xls', sheet_name="1.1", skiprows=6, header=None)

population_formatted = format_population_data(population)
cube = BaseIndicator()
cube.add_indicator(population_formatted, 'Население')
avg_age_formatted = format_population_data(population)
cube.add_indicator(avg_age_formatted, "Средний возраст")
cube.info()
cube.create_custom_indicator('"Население"*"Средний возраст"', "Базовый показатель")


norm = NormalizedIndicator(cube)
# print(cube.get_table('Базовый показатель'))
norm.create_normalized_indicator("Базовый показатель", method='minmax', new_indicator_name="Базовый показатель")
# print(norm.get_table("Базовый показатель"))

weights_data = {'Население': 2, 'Средний возраст': 160.0}
weighted_calc = WeightedIndicator(weights_data)

result = weighted_calc.apply_weights(
    cube=cube,
    year='2005',
    name='Взвешенный'
)
# print(weighted_calc.get_weighted_table('Взвешенный'))
# print(weighted_calc.weighted_indicators)

indicator = IntegralIndicator()
integral_result = indicator.calculate_integral_from_weights(
    weighted_indicator=weighted_calc,
    weighted_indicator_name='Взвешенный',
    year='2005',
    method='sum',
    name='Интегральный_демографический_показатель_2005'
)
print(integral_result)
# print(indicator.get('Интегральный_демографический_показатель_2005'))