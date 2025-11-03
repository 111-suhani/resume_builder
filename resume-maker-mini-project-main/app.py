from flask import Flask, render_template, request, jsonify, session, redirect, url_for, make_response
import pdfkit
import os
import json
from datetime import datetime

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # Needed for session

TEMPLATE_MAP = {
    'template1': 'resume_template1.html',
    'template2': 'resume_template2.html',
    'template3': 'resume_template3.html',
}

def get_selected_template():
    template_key = session.get('selected_template', 'template1')
    return TEMPLATE_MAP.get(template_key, 'resume_template1.html')

@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/resume-form')
def resume_form():
    return render_template('resume_form.html')

@app.route('/templates', methods=['GET'])
def templates_page():
    data = session.get('resume_data')
    return render_template('choose_template.html', resume=data, templates=TEMPLATE_MAP)

@app.route('/set-template', methods=['POST'])
def set_template():
    template = request.form.get('template')
    if template in TEMPLATE_MAP:
        session['selected_template'] = template
    return redirect(url_for('preview_resume'))

@app.route('/generate-resume', methods=['POST'])
def generate_resume():
    try:
        data = request.get_json()
        session['resume_data'] = data
        # Default to template1 if not set
        if 'selected_template' not in session:
            session['selected_template'] = 'template1'
        return render_template(get_selected_template(), resume=data)
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@app.route('/preview-resume')
def preview_resume():
    data = session.get('resume_data')
    if not data:
        return redirect(url_for('resume_form'))
    return render_template(get_selected_template(), resume=data)

@app.route('/preview-template')
def preview_template():
    template_key = request.args.get('template', 'template1')
    template_file = TEMPLATE_MAP.get(template_key, 'resume_template1.html')
    data = session.get('resume_data')
    if not data:
        # Provide placeholder data for preview
        data = {
            'full_name': 'John Doe',
            'email': 'john.doe@email.com',
            'phone': '+1 234 567 890',
            'linkedin': 'linkedin.com/in/johndoe',
            'github': 'github.com/johndoe',
            'objective': 'A passionate professional seeking new opportunities.',
            'skills': 'Python, Flask, JavaScript, SQL',
            'education': [
                {'college': 'Sample University', 'degree': 'B.Sc. Computer Science', 'year': '2022'}
            ],
            'projects': [
                {'name': 'Sample Project', 'desc': 'A web app for demonstration.'}
            ],
            'work_experience': [
                {'company': 'Sample Corp', 'role': 'Developer', 'duration': '2022-2023'}
            ],
            'certifications': 'Certified Python Developer',
            'hobbies': 'Reading, Coding, Hiking'
        }
    return render_template(template_file, resume=data)

@app.route('/live-preview', methods=['POST'])
def live_preview():
    data = request.get_json()
    template_file = get_selected_template()
    return render_template(template_file, resume=data)

@app.route('/download')
def download_pdf():
    data = session.get('resume_data')
    if not data:
        return redirect(url_for('resume_form'))
    rendered = render_template(get_selected_template(), resume=data)
    options = {
        'page-size': 'A4',
        'encoding': 'UTF-8',
        'enable-local-file-access': None,
        'quiet': ''
    }
    WKHTMLTOPDF_PATH = os.environ.get('WKHTMLTOPDF_PATH')
    if WKHTMLTOPDF_PATH:
        config = pdfkit.configuration(wkhtmltopdf=WKHTMLTOPDF_PATH)
    else:
        config = None

    # When generating PDF:
    pdf = pdfkit.from_string(rendered, False, options=options, configuration=config)
    response = make_response(pdf)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = 'attachment; filename=resume.pdf'
    return response

if __name__ == '__main__':
    app.run(debug=True) 