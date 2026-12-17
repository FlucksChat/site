import pandas as pd
import os

DB_FILE = "matches.csv"
RATINGS_FILE = "ratings.csv"

if not os.path.exists(DB_FILE):
    print("Ошибка: файл matches.csv не найден!")
    exit()

print("🔄 Запуск автоматического перерасчета VRS по новым правилам...")

# Загружаем историю
df_matches = pd.read_csv(DB_FILE)

# Очищаем глобальный рейтинг для чистого пересчета с нуля
ratings = {}

# Новая сбалансированная функция расчета
def calculate_vrs_real(rating_a, rating_b, k, p, stage_name):
    expected_a = 0.5 if rating_a == 0 and rating_b == 0 else 1 / (1 + 10 ** ((rating_b - rating_a) / 400))
    base_weight = 30 * k
    w = max(int(5 * k), int(round(base_weight * (1 - expected_a)))) if p == 1 else max(int(5 * k), int(round(base_weight * expected_a)))
    
    if str(stage_name).lower() in ["quarter-final", "semi-final", "playoff", "3rd-place", "final"]:
        loss_mod = 0.30  # Мягкое списание в плей-офф
    else:
        loss_mod = 0.60  # Жесткое списание в группах
        
    change_winner = w
    change_loser = -int(round(w * loss_mod))
    return (change_winner, change_loser) if p == 1 else (change_loser, change_winner)

# Проходим по всем матчам в хронологическом порядке
updated_rows = []
for idx, r in df_matches.iterrows():
    team_a, team_b = r['team_a'], r['team_b']
    stage = r['stage_name']
    k = r['k']
    p = r['p']
    
    # Берем рейтинги команд до этого матча
    old_ra = ratings.get(team_a, 0)
    old_rb = ratings.get(team_b, 0)
    
    # Считаем изменения по новой формуле
    ch_a, ch_b = calculate_vrs_real(old_ra, old_rb, k, p, stage)
    
    # Новые рейтинги после матча
    new_ra = max(0, old_ra + ch_a)
    new_rb = max(0, old_rb + ch_b)
    
    # Обновляем состояние в памяти
    ratings[team_a] = new_ra
    ratings[team_b] = new_rb
    
    # Сохраняем обновленную строку
    r['old_r_a'], r['old_r_b'] = old_ra, old_rb
    r['change_a'], r['change_b'] = ch_a, ch_b
    r['new_r_a'], r['new_r_b'] = new_ra, new_rb
    updated_rows.append(r)

# Перезаписываем matches.csv
df_updated = pd.DataFrame(updated_rows)
df_updated.to_csv(DB_FILE, index=False)
print("✅ История матчей matches.csv полностью пересчитана!")

# Перезаписываем ratings.csv
df_ratings = pd.DataFrame([{"team": team, "rating": rating} for team, rating in ratings.items()])
df_ratings.to_csv(RATINGS_FILE, index=False)
print("✅ Итоговые рейтинги в ratings.csv успешно обновлены!")
print("🎉 Всё готово! Теперь можете обновлять код в app.py и запускать Streamlit.")
