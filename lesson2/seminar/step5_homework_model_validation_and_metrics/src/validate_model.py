import json
import pickle
import sys
import yaml
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score


def load_params():
    """Загружает параметры из params.yaml"""
    with open("params.yaml", "r") as f:
        return yaml.safe_load(f)


def calculate_accuracy():
    """Пересчитывает accuracy на тестовой выборке"""
    params = load_params()
    
    # Загружаем модель
    with open("models/model.pkl", "rb") as f:
        model = pickle.load(f)
    
    # Загружаем данные
    df = pd.read_csv("data/processed/dataset.csv")
    
    X = df[["total_bill", "size"]]
    y = df["high_tip"]
    
    # Разделяем данные
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=params["test_size"], random_state=params["seed"]
    )
    
    # Предсказания и accuracy
    y_pred = model.predict(X_test)
    return accuracy_score(y_test, y_pred)


def validate_model():
    """Проверяет, соответствует ли модель минимальному порогу accuracy"""
    params = load_params()
    accuracy_min = params.get("accuracy_min", 0.8)  
    
    # Пробуем прочитать accuracy из файла с метриками
    try:
        with open("metrics/metrics.json", "r") as f:
            metrics = json.load(f)
        accuracy = metrics.get("accuracy")
        if accuracy is None:
            print("В metrics.json отсутствует ключ 'accuracy'. Пересчитываем...")
            accuracy = calculate_accuracy()
    except FileNotFoundError:
        print("Файл metrics/metrics.json не найден. Пересчитываем accuracy...")
        accuracy = calculate_accuracy()
    except json.JSONDecodeError:
        print("Ошибка чтения metrics.json. Пересчитываем accuracy...")
        accuracy = calculate_accuracy()
    
    print(f"Текущий accuracy: {accuracy:.4f}")
    print(f"Минимальный порог accuracy: {accuracy_min:.4f}")
    
    # Сравниваем с порогом
    if accuracy >= accuracy_min:
        print("Модель прошла валидацию: accuracy >= порог")
        return True
    else:
        print(f"Модель не прошла валидацию: {accuracy:.4f} < {accuracy_min:.4f}")
        return False


if __name__ == "__main__":
    try:
        if validate_model():
            sys.exit(0)  # Успешное завершение
        else:
            sys.exit(1)  # Ошибка: модель не прошла валидацию
    except Exception as e:
        print(f"❌ Ошибка при валидации модели: {e}")
        sys.exit(2)  # Ошибка выполнения