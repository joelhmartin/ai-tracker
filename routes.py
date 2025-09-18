from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from sqlalchemy import func
from app import db
from models import Prompt, Brand, MentionLog
from services import run_all_prompts

main = Blueprint('main', __name__)

@main.route('/')
def index():
    """Dashboard: Shows latest results and historical chart data."""
    prompts = Prompt.query.order_by(Prompt.text).all()
    brands = Brand.query.order_by(Brand.name).all()

    # Find the run_id of the last run based on timestamp
    last_run_tuple = db.session.query(MentionLog.run_id).order_by(MentionLog.timestamp.desc()).first()
    
    results_map = {}
    last_run_timestamp = None
    if last_run_tuple:
        last_run_id = last_run_tuple[0]
        latest_logs = MentionLog.query.filter_by(run_id=last_run_id).all()
        if latest_logs:
            last_run_timestamp = latest_logs[0].timestamp
        # Create a lookup dictionary for easy access in the template: {(prompt_id, brand_id): log_object}
        results_map = {(log.prompt_id, log.brand_id): log for log in latest_logs}

    return render_template('index.html', 
                           prompts=prompts, 
                           brands=brands, 
                           results_map=results_map,
                           last_run_timestamp=last_run_timestamp)

@main.route('/prompts', methods=['GET', 'POST'])
def manage_prompts():
    """Page to add, view, and delete prompts."""
    if request.method == 'POST':
        prompt_text = request.form.get('prompt_text')
        if prompt_text:
            if not Prompt.query.filter_by(text=prompt_text).first():
                new_prompt = Prompt(text=prompt_text)
                db.session.add(new_prompt)
                db.session.commit()
                flash('Prompt added successfully!', 'success')
            else:
                flash('This prompt already exists.', 'warning')
        else:
            flash('Prompt text cannot be empty.', 'danger')
        return redirect(url_for('main.manage_prompts'))

    prompts = Prompt.query.order_by(Prompt.id.desc()).all()
    return render_template('prompts.html', prompts=prompts)

@main.route('/prompts/delete/<int:prompt_id>', methods=['POST'])
def delete_prompt(prompt_id):
    prompt = Prompt.query.get_or_404(prompt_id)
    # Cascade delete related logs
    MentionLog.query.filter_by(prompt_id=prompt.id).delete()
    db.session.delete(prompt)
    db.session.commit()
    flash('Prompt and all its logs have been deleted.', 'success')
    return redirect(url_for('main.manage_prompts'))

@main.route('/brands', methods=['GET', 'POST'])
def manage_brands():
    """Page to add, view, and delete brands."""
    if request.method == 'POST':
        brand_name = request.form.get('brand_name')
        if brand_name:
            if not Brand.query.filter_by(name=brand_name).first():
                new_brand = Brand(name=brand_name)
                db.session.add(new_brand)
                db.session.commit()
                flash('Brand added successfully!', 'success')
            else:
                flash('This brand already exists.', 'warning')
        else:
            flash('Brand name cannot be empty.', 'danger')
        return redirect(url_for('main.manage_brands'))

    brands = Brand.query.order_by(Brand.name).all()
    return render_template('brands.html', brands=brands)

@main.route('/brands/delete/<int:brand_id>', methods=['POST'])
def delete_brand(brand_id):
    brand = Brand.query.get_or_404(brand_id)
    # Cascade delete related logs
    MentionLog.query.filter_by(brand_id=brand.id).delete()
    db.session.delete(brand)
    db.session.commit()
    flash('Brand and all its logs have been deleted.', 'success')
    return redirect(url_for('main.manage_brands'))

# --- API Endpoints ---

@main.route('/api/run-now', methods=['POST'])
def run_now():
    """API endpoint to trigger a manual run of all prompts."""
    try:
        run_all_prompts()
        return jsonify({'status': 'success', 'message': 'All prompts are being processed.'})
    except Exception as e:
        return jsonify({'status': 'error', 'message': str(e)}), 500

@main.route('/api/chart-data')
def chart_data():
    """API endpoint to provide data for the historical trend chart."""
    brands = Brand.query.all()
    chart_data = {'labels': [], 'datasets': []}

    # Get all distinct runs, ordered by time
    runs = db.session.query(
        MentionLog.run_id,
        func.min(MentionLog.timestamp).label('run_time')
    ).group_by(MentionLog.run_id).order_by('run_time').limit(30).all() # Limit to last 30 runs

    chart_data['labels'] = [run.run_time.strftime('%Y-%m-%d %H:%M') for run in runs]

    # Define a color palette for the chart
    colors = ['#0d6efd', '#198754', '#dc3545', '#ffc107', '#0dcaf0', '#6f42c1']

    for i, brand in enumerate(brands):
        brand_dataset = {
            'label': brand.name,
            'data': [],
            'borderColor': colors[i % len(colors)],
            'backgroundColor': colors[i % len(colors)] + '33', # Add alpha for fill
            'fill': True,
            'tension': 0.1
        }
        for run in runs:
            # For each run, calculate the percentage of mentions for this brand
            total_prompts_in_run = db.session.query(func.count(MentionLog.id)).filter_by(
                run_id=run.run_id, brand_id=brand.id
            ).scalar()
            
            mentioned_in_run = db.session.query(func.count(MentionLog.id)).filter_by(
                run_id=run.run_id, brand_id=brand.id, mentioned=True
            ).scalar()

            if total_prompts_in_run > 0:
                percentage = (mentioned_in_run / total_prompts_in_run) * 100
            else:
                percentage = 0
            brand_dataset['data'].append(round(percentage, 2))

        chart_data['datasets'].append(brand_dataset)

    return jsonify(chart_data)