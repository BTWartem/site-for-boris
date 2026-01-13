import os
import logging
from datetime import datetime  # Правильный импорт!
from flask import Flask, render_template, request, flash, redirect, url_for
from flask_mail import Mail, Message
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'dev-key')

# Конфигурация почты
app.config.update(
    MAIL_SERVER='smtp.yandex.ru',
    MAIL_PORT=587,
    MAIL_USE_TLS=True,
    MAIL_USE_SSL=False,
    MAIL_USERNAME=os.environ.get('MAIL_USERNAME'),
    MAIL_PASSWORD=os.environ.get('MAIL_PASSWORD'),
    MAIL_DEFAULT_SENDER=os.environ.get('MAIL_DEFAULT_SENDER'),
    MAIL_TIMEOUT=30
)

mail = Mail(app)
logging.basicConfig(level=logging.INFO)

# Простые маршруты для страниц
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/about')
def about():
    return render_template('about.html')

@app.route('/services')
def services():
    return render_template('services.html')

@app.route('/services/logistics')
def service_logistics():
    return render_template('services/logistics.html')

@app.route('/services/consulting')
def service_consulting():
    return render_template('services/consulting.html')

@app.route('/services/chb-trading')
def service_chb_trading():
    return render_template('services/chb-trading.html')

@app.route('/services/sandwave')
def service_sandwave():
    return render_template('services/sandwave.html')

@app.route('/services/china-office')
def service_china_office():
    return render_template('services/china-office.html')

@app.route('/contacts')
def contacts():
    return render_template('contacts.html')

@app.route('/application', methods=['GET', 'POST'])
def application():
    if request.method == 'POST':
        form_data = {
            'name': request.form.get('name', '').strip(),
            'phone': request.form.get('phone', '').strip(),
            'email': request.form.get('email', '').strip(),
            'message': request.form.get('message', '').strip(),
            'website': request.form.get('website', '').strip(),
            'service': request.form.get('service', '')
        }
        
        print(f"DEBUG: Получена заявка от {form_data['name']}")
        
        # Honeypot проверка
        if form_data['website']:
            flash('Заявка отклонена', 'error')
            return redirect(url_for('application'))
        
        # Валидация
        errors = []
        if not form_data['name'] or len(form_data['name']) < 2:
            errors.append('Введите имя (минимум 2 символа)')
        if not form_data['phone']:
            errors.append('Введите телефон')
        if not form_data['email'] or '@' not in form_data['email']:
            errors.append('Введите корректный email')
        
        if errors:
            for error in errors:
                flash(f'❌ {error}', 'error')
            return render_template('application.html', form_data=form_data)
        
        try:
            # Определяем услугу
            service_names = {
                'logistics': 'Логистика',
                'consulting': 'Консалтинг',
                'chb-trading': 'CHB Trading',
                'sandwave': 'Sandwave',
                'china-office': 'Офис в Китае',
                'other': 'Другое',
                '': 'Общая заявка'
            }
            service = service_names.get(form_data['service'], 'Общая заявка')
            
            # Формируем письмо - ТЕПЕРЬ ПРАВИЛЬНО!
            body = f'''НОВАЯ ЗАЯВКА С САЙТА

Услуга: {service}
Имя: {form_data['name']}
Телефон: {form_data['phone']}
Email: {form_data['email']}
Сообщение: {form_data['message']}

---
Дата: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
'''
            
            msg = Message(
                subject=f'Заявка: {form_data["name"]} - {service}',
                recipients=['artemrad@yandex.ru'],
                body=body
            )
            
            print(f"DEBUG: Отправляю письмо...")
            mail.send(msg)
            print(f"DEBUG: Письмо отправлено успешно!")
            
            flash('✅ Заявка успешно отправлена! Мы свяжемся с вами в ближайшее время.', 'success')
            return redirect(url_for('application'))
            
        except Exception as e:
            print(f"DEBUG: Ошибка отправки: {e}")
            flash(f'❌ Ошибка отправки: {str(e)}', 'error')
            return render_template('application.html', form_data=form_data)
    
    return render_template('application.html', form_data={})

@app.route('/test-mail')
def test_mail():
    try:
        msg = Message(
            subject='Тест почты',
            recipients=['artemrad@yandex.ru'],
            body='Тестовое письмо работает!'
        )
        mail.send(msg)
        return '✅ Тестовое письмо отправлено!'
    except Exception as e:
        return f'❌ Ошибка: {e}'

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
