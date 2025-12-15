from flask import Flask, render_template, request, redirect, url_for, flash
import os
from weasyprint import HTML


app = Flask(__name__)
app.secret_key = 'supersecretkey'  # غيرها في الإنتاج

# الصفحة الرئيسية
@app.route('/')
def index():
    return render_template('index.html')

# نموذج إدخال البيانات
@app.route('/form', methods=['GET', 'POST'])
def form():
    if request.method == 'POST':
        # جمع البيانات من النموذج
        data = {
            'name': request.form['name'],
            'title': request.form['title'],
            'email': request.form['email'],
            'phone': request.form['phone'],
            'address': request.form['address'],
            'summary': request.form['summary'],
            'experience': request.form['experience'].split('\n'),
            'education': request.form['education'].split('\n'),
            'skills': request.form['skills'].split(','),
            'template': request.form['template']
        }
        return redirect(url_for('preview', **data))
    return render_template('form.html')

# معاينة السيرة
@app.route('/preview')
def preview():
    data = {
        'name': request.args.get('name'),
        'title': request.args.get('title'),
        'email': request.args.get('email'),
        'phone': request.args.get('phone'),
        'address': request.args.get('address'),
        'summary': request.args.get('summary'),
        'experience': request.args.getlist('experience'),
        'education': request.args.getlist('education'),
        'skills': request.args.getlist('skills'),
        'template': request.args.get('template', 'template1')
    }
    template_name = f"templates/{data['template']}.html"
    if not os.path.exists(f"templates/{data['template']}.html"):
        flash("القالب غير موجود!")
        data['template'] = 'template1'
    return render_template(f"{data['template']}.html", **data)

# توليد PDF
@app.route('/download_pdf')
def download_pdf():
    # نفس الكود الذي جمعناه في preview
    data = {
        'name': request.args.get('name'),
        'title': request.args.get('title'),
        'email': request.args.get('email'),
        'phone': request.args.get('phone'),
        'address': request.args.get('address'),
        'summary': request.args.get('summary'),
        'experience': request.args.getlist('experience'),
        'education': request.args.getlist('education'),
        'skills': request.args.getlist('skills'),
        'template': request.args.get('template', 'template1')
    }

    # تحقق من وجود القالب
    template_file = f"templates/{data['template']}.html"
    if not os.path.exists(template_file):
        flash("القالب غير موجود!")
        return redirect(url_for('form'))

    # رندر القالب كصفحة HTML
    rendered_html = render_template(f"{data['template']}.html", **data)

    # تحويل HTML إلى PDF
    html = HTML(string=rendered_html, base_url=request.base_url)
    pdf = html.write_pdf()

    # إرسال الملف كتنزيل
    from io import BytesIO
    f = BytesIO()
    f.write(pdf)
    f.seek(0)

    filename = f"{data['name']}_السيرة_الذاتية.pdf".replace(" ", "_")

    return app.response_class(
        f,
        mimetype="application/pdf",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )

if __name__ == '__main__':
    os.makedirs('data', exist_ok=True)
    app.run(debug=True)
