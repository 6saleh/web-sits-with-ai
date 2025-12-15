# استخدم slim عشان الحجم يفضل صغير
FROM python:3.11-slim

# حط العربيات (unicode) عشان ميظهرش علامات استفهام
ENV PYTHONDONTWRITEBYTECODE 1
ENV PYTHONUNBUFFERED 1

WORKDIR /app

# نقل الـrequirements أولاً لأنهم أقل تغيير، يستغل cache
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# دلوقتي نقل باقي الكود
COPY . .

# expose البورت 5000
EXPOSE 5000

# نستخدم gunicorn في الإنتاج عشان يقدر يشغل أكتر من worker
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
