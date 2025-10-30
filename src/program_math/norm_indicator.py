import numpy as np
import pandas as pd
from .cube import Cube

class NormalizedIndicator(Cube):    
    def __init__(self, source_cube):
        super().__init__(None)
        
        self.source_cube = source_cube
        self.regions = source_cube.regions.copy()
        self.years = source_cube.years.copy()
        self.region_to_idx = source_cube.region_to_idx.copy()
        self.year_to_idx = source_cube.year_to_idx.copy()
        
        self.cube = np.zeros((len(self.regions), len(self.years), 0))
        self.indicators = []
        self.indicator_to_idx = {}
        
        print(f"Создан NormalizedIndicator для куба: {source_cube.cube.shape}")
        
    def create_normalized_indicator(self, indicator_name, method='minmax', new_indicator_name=None):
        """Создает нормализованную версию указанного показателя и добавляет в свой куб"""
        if indicator_name not in self.source_cube.indicator_to_idx:
            print(f"Показатель '{indicator_name}' не найден в исходном кубе")
            return
        
        if new_indicator_name is None:
            new_indicator_name = f"{indicator_name} ({method})"
        
        if new_indicator_name in self.indicators:
            print(f"Нормализованный показатель '{new_indicator_name}' уже существует")
            return

        data = self.source_cube.get_indicator_data(indicator_name)

        if data is None:
            print(f"Не удалось получить данные из показателя {indicator_name}")
            return
        
        if method == 'z-score':
            # Z-нормализация: (x - mean) / std
            mean = np.nanmean(data)
            std = np.nanstd(data)
            if std == 0:
                print("Стандартное отклонение равно 0, нормализация невозможна")
                return
            normalized_data = (data - mean) / std
            
        elif method == 'minmax':
            # Min-Max нормализация: (x - min) / (max - min)
            min_val = np.nanmin(data)
            max_val = np.nanmax(data)
            if max_val == min_val:
                print("Минимум и максимум равны, нормализация невозможна")
                return
            normalized_data = (data - min_val) / (max_val - min_val)
            
        elif method == 'robust':
            # Robust нормализация: (x - median) / IQR
            median = np.nanmedian(data)
            q75, q25 = np.nanpercentile(data, [75, 25])
            iqr = q75 - q25
            if iqr == 0:
                print("IQR равно 0, нормализация невозможна")
                return
            normalized_data = (data - median) / iqr
            
        else:
            print(f"Метод '{method}' не поддерживается. Доступные: z-score, minmax, robust")
            return
        self._add_normalized_data(normalized_data, new_indicator_name)
        print(f"Создан нормализованный показатель '{new_indicator_name}' методом {method}")

    def _add_normalized_data(self, normalized_data, indicator_name):
        """Внутренний метод для добавления нормализованных данных в куб"""
        new_cube = np.zeros((self.cube.shape[0], self.cube.shape[1], self.cube.shape[2] + 1))
        if self.cube.shape[2] > 0:
            new_cube[:, :, :self.cube.shape[2]] = self.cube
        new_cube[:, :, -1] = normalized_data
        self.cube = new_cube
        self.indicators.append(indicator_name)
        self.indicator_to_idx[indicator_name] = len(self.indicators) - 1

    def copy_normalized_to_source(self, normalized_indicator_name, target_indicator_name=None):
        """Копирует нормализованный показатель обратно в исходный куб"""
        if normalized_indicator_name not in self.indicator_to_idx:
            print(f"Нормализованный показатель '{normalized_indicator_name}' не найден")
            return
        
        if target_indicator_name is None:
            target_indicator_name = normalized_indicator_name
        
        # Создаем фиктивный formatted_data для добавления в исходный куб
        dummy_formatted = (
            {region: idx for idx, region in enumerate(self.regions)},
            {year: idx for idx, year in enumerate(self.years)},
            pd.DataFrame(self.get_table(normalized_indicator_name))
        )
        
        self.source_cube.add_indicator(dummy_formatted, target_indicator_name)
        print(f"Нормализованный показатель '{normalized_indicator_name}' скопирован в исходный куб как '{target_indicator_name}'")