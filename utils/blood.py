def analyze_blood_test(values: dict):
    """
    تحلیل کامل آزمایش خون
    ورودی: دیکشنری شامل داده‌های آزمایش
    خروجی:
        {
            "summary": "...",
            "symptoms": "...",
            "details": "..."
        }
    """

    details = []
    symptoms = []
    abnormal_count = 0

    # کمک کننده برای ساخت خروجی
    def add_result(name, value, low, high, low_msg, high_msg, normal_msg):
        nonlocal abnormal_count

        if value < low:
            abnormal_count += 1
            symptoms.append(f"🔴 {name}: {low_msg}")
            details.append(f"{name}: مقدار {value} پایین است — {low_msg}")
        elif value > high:
            abnormal_count += 1
            symptoms.append(f"🟠 {name}: {high_msg}")
            details.append(f"{name}: مقدار {value} بالا است — {high_msg}")
        else:
            details.append(f"🟢 {name}: {normal_msg}")

    # -------------------------------
    # WBC (هزار در میکرولیتر)
    # -------------------------------
    wbc = float(values["WBC"])
    add_result(
        "WBC",
        wbc,
        4, 11,
        "احتمال ضعف سیستم ایمنی یا مشکلات مغز استخوان.",
        "احتمال عفونت، التهاب یا بیماری‌های عفونی.",
        "در محدوده طبیعی است."
    )

    # -------------------------------
    # RBC (میلیون در µL)
    # -------------------------------
    rbc = float(values["RBC"])
    add_result(
        "RBC",
        rbc,
        4.5, 5.9,
        "احتمال کم‌خونی.",
        "احتمال غلظت خون.",
        "نرمال است."
    )

    # -------------------------------
    # Hemoglobin (g/dL)
    # -------------------------------
    hgb = float(values["Hemoglobin"])
    add_result(
        "Hemoglobin",
        hgb,
        13, 17,
        "کم‌خونی یا نقص تغذیه‌ای.",
        "غلظت خون یا مشکلات ریوی/قلبی.",
        "در محدوده طبیعی است."
    )

    # -------------------------------
    # Hematocrit (%)
    # -------------------------------
    hct = float(values["Hematocrit"])
    add_result(
        "Hematocrit",
        hct,
        38, 52,
        "احتمال کم‌خونی.",
        "غلظت خون یا کم‌آبی.",
        "نرمال است."
    )

    # -------------------------------
    # Platelets
    # -------------------------------
    platelets = float(values["Platelets"])
    add_result(
        "Platelets",
        platelets,
        150, 450,
        "خطر خونریزی یا مشکلات انعقادی.",
        "احتمال التهاب یا مشکلات مغز استخوان.",
        "در محدوده نرمال است."
    )

    # -------------------------------
    # Glucose (mg/dL)
    # -------------------------------
    glucose = float(values["Glucose"])
    add_result(
        "Glucose",
        glucose,
        70, 100,
        "قند خون پایین (هیپوگلایسمی).",
        "قند خون بالا (پره‌دیابت یا دیابت).",
        "در محدوده نرمال است."
    )

    # -------------------------------
    # Creatinine (mg/dL)
    # -------------------------------
    creat = float(values["Creatinine"])
    add_result(
        "Creatinine",
        creat,
        0.6, 1.3,
        "کمبود توده عضلانی یا مشکلات تغذیه‌ای.",
        "احتمال کاهش عملکرد کلیه.",
        "در محدوده طبیعی است."
    )

    # -------------------------------
    # SUMMARY
    # -------------------------------
    if abnormal_count == 0:
        summary = "نتایج آزمایش کاملاً طبیعی است."
    elif abnormal_count <= 2:
        summary = "چند مورد خارج از محدوده طبیعی دیده شد؛ پیشنهاد می‌شود بررسی شود."
    else:
        summary = "موارد غیرطبیعی متعدد مشاهده شد؛ نیاز به بررسی پزشکی جدی دارد."

    return {
        "summary": summary,
        "symptoms": "\n".join(symptoms) if symptoms else "هیچ علامت غیرطبیعی یافت نشد.",
        "details": "\n".join(details),
    }