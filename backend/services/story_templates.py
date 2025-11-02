"""
Story Templates and Mappings for Tunisian Dialect
"""

TEMPLATES = {
    "soil_status": {
        "critical_low": {
            "opening": [
                "يا مبروكة، التربة ناشفة برشة!",
                "الأرض عطشانة برشة!",
                "التربة يابسة برشة يا مبروكة!"
            ],
            "severity": [
                "الطماطم في خطر",
                "ممكن يذبل الزرع",
                "لازم نتحرك بسرعة"
            ],
            "action": [
                "لازم نسقي دلوقتي",
                "سقّي توّة",
                "ما تستنّاش برشة"
            ]
        },
        "moderate_dry": {
            "opening": [
                "التربة ناشفة شوية",
                "الماء بدا يقلّ في التربة",
                "الزرع بدا يحتاج ماء"
            ],
            "recommendation": [
                "نسقيو العشية يكون أحسن",
                "لازم نسقي قريب",
                "نسقيو في وقت الظل"
            ],
            "reassurance": [
                "مش مستعجل برشة",
                "عندنا وقت شوية",
                "الحالة ما زالت مليحة"
            ]
        },
        "optimal": {
            "opening": [
                "مبروك! التربة في حالة مليحة",
                "الزرع فرحان، الماء كافي",
                "كل شيء على ما يرام"
            ],
            "status": [
                "الرطوبة مضبوطة",
                "الماء كافي",
                "التربة طرية مليح"
            ],
            "encouragement": [
                "واصلي هكذا!",
                "النظام يخدم مليح",
                "وفّرنا ماء برشة"
            ]
        },
        "too_wet": {
            "opening": [
                "التربة فيها ماء برشة!",
                "الأرض مبلّلة برشة",
                "الماء كثّر شوية"
            ],
            "warning": [
                "ممكن تعفّن الجذور",
                "الماء الزايد مش مليح",
                "التربة تحتاج تنشف شوية"
            ],
            "action": [
                "ما نسقّيوش اليومين الجايين",
                "نستنّاو باش تنشف",
                "نوقّفو الري شوية"
            ]
        }
    }
}

COMPARISONS = {
    "water_volumes": {
        10: "جردل صغير",
        20: "جردل كبير",
        50: "برميل صغير",
        100: "5 جرادل كبار",
        200: "باش تسقي شجرة زيتون",
        500: "باش تسقي 3 شجرات زيتون"
    },
    "money": {
        0.5: "ثمن خبزة",
        1.0: "ثمن كيلو طماطم",
        2.0: "ثمن كيلو بصل",
        5.0: "ثمن 10 خبزات"
    }
}

ICON_MAPPINGS = {
    "scenarios": {
        "critical_low": {
            "primary": "plant_wilting.svg",
            "emotion": "face_urgent.svg",
            "context": ["sun_extreme.svg", "alert.svg"]
        },
        "moderate_dry": {
            "primary": "plant_thirsty.svg",
            "emotion": "face_concerned.svg",
            "context": ["sun_strong.svg"]
        },
        "optimal": {
            "primary": "plant_happy.svg",
            "emotion": "face_happy.svg",
            "context": ["checkmark.svg"]
        },
        "too_wet": {
            "primary": "plant_drowning.svg",
            "emotion": "face_worried.svg",
            "context": ["water_drops.svg", "warning.svg"]
        }
    }
}
