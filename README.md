---
title: TantaFlow
emoji: 🚌
colorFrom: blue
colorTo: indigo
sdk: docker
app_port: 8501
---

# 🚌 TantaFlow — Smart Route Planner for Tanta Bus Stops

منصة ذكية لاختيار ومقارنة أسرع وأقصر مسار بين مواقف مدينة طنطا باستخدام خوارزميات الذكاء الاصطناعي (**BFS**, **DFS**, **UCS**, **A\***).

## Features | المميزات
- **🧠 وضع الخوارزميات (Algorithms Mode):** تشغيل ومقارنة خوارزميات البحث الأربع من حيث المسافة، العقد المستكشفة، زمن التنفيذ، وتأثير الـ Heuristic في `A*` مع رسوم بيانية وخريطة Folium تفاعلية.
- **🚀 الوضع السريع (Quick Mode):** واجهة مبسطة لحساب المسافة، الزمن التقديري للرحلة، الأجرة بالجنيه المصري، ومطابقتها مع الميزانية المتاحة.
- **🌓 المظهر الفاتح والداكن (Light / Dark Mode):** واجهة ثنائية اللغة (عربي / إنجليزي).

## Run Locally | التشغيل محلياً
```bash
pip install -r requirements.txt
streamlit run FINAL.py
```
