def calculate_bmi(weight, height):
    # Формула: вага (кг) / (зріст (м) ^ 2)
    bmi = weight / ((height / 100) ** 2)
    return round(bmi, 1)

def get_bmi_category(bmi):
    if bmi < 18.5: return "Недостатня вага"
    if bmi < 25: return "Норма"
    if bmi < 30: return "Надмірна вага"
    return "Ожиріння"

def calculate_calories(weight, height, age, gender, activity_level):
    if gender == "Чоловік":
        bmr = 10 * weight + 6.25 * height - 5 * age + 5
    else:
        bmr = 10 * weight + 6.25 * height - 5 * age - 161

    return int(bmr * activity_level)