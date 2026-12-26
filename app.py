from flask import Flask, request, jsonify, render_template, redirect, url_for, session, flash
from config import Config
from models import db, bcrypt, User, UserSponsor, UserInfluncer, Campaign, Ads, AdRequest, AdRequest2
from datetime import datetime
from flask_cors import CORS
from flask_login import LoginManager, login_user, login_required, logout_user, current_user, UserMixin

app = Flask(__name__)
app.config.from_object(Config)

# Set the secret key to a sufficiently random value
app.config['SECRET_KEY'] = 'your_random_secret_key_here'

db.init_app(app)
bcrypt.init_app(app)

# with app.app_context():
#     db.create_all()
with app.app_context():
    db.create_all()

    # Hardcoded admin credentials
    ADMIN_USER = 'Admin'
    ADMIN_EMAIL = 'admin@a.com'
    ADMIN_PASSWORD = '1'
    print(f"Admin password hash: {ADMIN_PASSWORD}")

    admin_user = User(email=ADMIN_EMAIL, password=ADMIN_PASSWORD, role='Admin')
    if not User.query.filter_by(email=ADMIN_EMAIL).first():
        db.session.add(admin_user)
        db.session.commit()


CORS(app, supports_credentials=True)

# Initialize LoginManager
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'


@login_manager.user_loader
def load_user(user_email):
    print(f"Loading user with email: {user_email}")
    return User.query.get(user_email)

# Hardcoded admin credentials
# ADMIN_USER = 'Admin'
# ADMIN_EMAIL = 'admin@a.com'
# ADMIN_PASSWORD = bcrypt.generate_password_hash('1').decode('utf-8')
# print(f"Admin password hash: {ADMIN_PASSWORD}")

# admin_user = User(email=ADMIN_EMAIL, password=ADMIN_PASSWORD, role='Admin')
# if not User.query.filter_by(email=ADMIN_EMAIL).first():
#     db.session.add(admin_user)
#     db.session.commit()


@app.route("/")
def home():
    return render_template("HomeView.html")

@app.route("/dashboard", methods=["GET", "POST"])
@login_required
def dashboard():
    campaigns = Campaign.query.all()
    return render_template('dashboard.html', campaigns=campaigns)

@app.route("/register", methods=["POST", "GET"])
def register():
    if request.method == "POST":
        data = request.form
        role = data.get("role")

        if role not in ["Sponsor", "Influncer"]:
            return render_template('error.html', message="Invalid role specified")


        email = data.get("email")
        password = data.get("password")
        city = data.get("city")

        if role == "Sponsor":
            company_name = data.get("company_name")
            industry = data.get("industry")
            type_firm = data.get("type_firm")
            valution_firm = data.get("valution_firm")
            total_budget_campaigns = data.get("total_budget_campaigns")
            last_loggedin = datetime.now()

            if not email or not company_name or not password or not city or not industry or not type_firm or not valution_firm or not total_budget_campaigns:
                return render_template('error.html', message="All fields are required")


            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                return render_template('error.html', message="User already exists")


            new_user = User(email=email, password=password, role=role)
            new_sponsor = UserSponsor(email=email, company_name=company_name, city=city, industry=industry, type_firm=type_firm, valution_firm=valution_firm, total_budget_campaigns=total_budget_campaigns, last_loggedin=last_loggedin)

            try:
                db.session.add(new_user)
                db.session.add(new_sponsor)
                db.session.commit()
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                return render_template('error.html', message="Failed to create user")


        elif role == "Influncer":
            influncer_name = data.get("influncer_name")
            platform_famous_name = data.get("platform_famous_name")
            number_followers = data.get("number_followers")
            niche = data.get("niche")
            min_fee = data.get("min_fee")
            last_loggedin = datetime.now()

            if not email or not influncer_name or not password or not city or not platform_famous_name or not number_followers or not niche or not min_fee:
                return render_template('error.html', message="All fields are required")

            existing_user = User.query.filter_by(email=email).first()
            if existing_user:
                return render_template('error.html', message="User already exists")

            new_user = User(email=email, password=password, role=role)
            new_influncer = UserInfluncer(email=email, influncer_name=influncer_name, city=city, platform_famous_name=platform_famous_name, number_followers=number_followers, niche=niche, min_fee=min_fee, last_loggedin=last_loggedin)

            try:
                db.session.add(new_user)
                db.session.add(new_influncer)
                db.session.commit()
                return redirect(url_for('login'))
            except Exception as e:
                db.session.rollback()
                return render_template('error.html', message="Failed to create user")

    return render_template('register.html')


@app.route("/login", methods=["POST", "GET"])
def login():
    if request.method == "POST":
        email = request.form.get("email")
        password = request.form.get("password")

        user = User.query.filter_by(email=email).first()

        if user:
            print(f"Found user: {user.email}")
            print(f"Stored hashed password: {user.password}")
            print(f"Entered password: {password}")

        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=True)
            print(f"Logged in user: {user.email}")

            if user.role == 'Sponsor':
                return redirect(url_for('sponsor_dashboard'))
            elif user.role == 'Influncer':
                return redirect(url_for('influncer_dashboard'))
            else:
                return redirect(url_for('admin_dashboard'))            
        else:
            print("Invalid credentials")
            return render_template('error.html', message="Invalid credentials")

    return render_template('login.html')


@app.route("/sponsor_dashboard", methods=["GET", "POST"])
@login_required
def sponsor_dashboard():
    if current_user.flagged:
        return render_template('error.html', message="Your account has been flagged.")

    search_query = request.args.get('search', '')
    if search_query:
        influencers = UserInfluncer.query.filter(
            (UserInfluncer.influncer_name.ilike(f'%{search_query}%')) |
            (UserInfluncer.niche.ilike(f'%{search_query}%'))
        ).all()
    else:
        influencers = UserInfluncer.query.all()

    influencers_by_niche = {}
    for influencer in influencers:
        if influencer.niche not in influencers_by_niche:
            influencers_by_niche[influencer.niche] = []
        influencers_by_niche[influencer.niche].append(influencer)

    return render_template('sponsor_dashboard.html', influencers_by_niche=influencers_by_niche)


@app.route("/influncer_dashboard", methods=["GET", "POST"])
@login_required
def influncer_dashboard():
    if current_user.flagged:
        return render_template('error.html', message="Your account has been flagged.")
    search_query = request.form.get('search_query', '')
    if search_query:
        campaigns = Campaign.query.filter(
            (Campaign.public_private == 'public') & 
            (Campaign.flagged == False) & (
                (Campaign.campaign_name.ilike(f'%{search_query}%')) |
                (Campaign.description.ilike(f'%{search_query}%'))
            )
        ).all()
    else:
        campaigns = Campaign.query.filter_by(public_private='public', flagged=False).all()

    return render_template('influncer_dashboard.html', campaigns=campaigns)

@app.route("/campaign/<int:campaign_id>")
@login_required
def view_campaign(campaign_id):
    campaign = Campaign.query.get_or_404(campaign_id)
    return render_template('view_campaign.html', campaign=campaign)

@app.route("/ad/<int:ad_id>")
@login_required
def view_ad(ad_id):
    ad = Ads.query.get_or_404(ad_id)
    return render_template('view_ad.html', ad=ad)



@app.route("/admin_dashboard", methods=["GET", "POST"])
@login_required
def admin_dashboard():
    if current_user.email != ADMIN_EMAIL:
        return render_template('error.html', message="Access denied")

    sponsors = UserSponsor.query.all()
    influencers = UserInfluncer.query.all()
    campaigns = Campaign.query.all()
    ads = Ads.query.all()

    if request.method == "POST":
        flag_type = request.form.get("flag_type")
        item_id = request.form.get("item_id")

        if flag_type == "sponsor":
            sponsor = UserSponsor.query.filter_by(email=item_id).first()
            if sponsor:
                sponsor.flagged = not sponsor.flagged
                user = User.query.filter_by(email=item_id).first()
                user.flagged = sponsor.flagged

        elif flag_type == "influencer":
            influencer = UserInfluncer.query.filter_by(email=item_id).first()
            if influencer:
                influencer.flagged = not influencer.flagged
                user = User.query.filter_by(email=item_id).first()
                user.flagged = influencer.flagged

        elif flag_type == "campaign":
            campaign = Campaign.query.filter_by(id=item_id).first()
            if campaign:
                campaign.flagged = not campaign.flagged

        elif flag_type == "ad":
            ad = Ads.query.filter_by(id=item_id).first()
            if ad:
                ad.flagged = not ad.flagged

        try:
            db.session.commit()
            flash("Item flag status changed successfully", "success")
        except Exception as e:
            db.session.rollback()
            flash("Failed to change flag status", "danger")

    return render_template('admin_dashboard.html', sponsors=sponsors, influencers=influencers, campaigns=campaigns, ads=ads)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route("/campaigns", methods=["GET", "POST"])
@login_required
def manage_campaigns():
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    if request.method == "POST":
        user = UserSponsor.query.filter_by(email=current_user.email).first()
        data = request.form
        print(data)

        campaign_name = data.get("campaign_name")
        description = data.get("description")
        budget = data.get("budget")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        public_private = data.get("public_private")
        niche = data.get("niche")
        goal = data.get("goal")
        status = data.get("status")

        if not campaign_name or not description or not public_private or not budget or not start_date or not end_date or not niche or not goal or not status:
            return render_template('error.html', message="All fields are required")

        new_campaign = Campaign(
            sponsor_email=user.email,
            campaign_name=campaign_name,
            description=description,
            budget=budget,
            start_date=datetime.strptime(start_date, "%Y-%m-%d"),
            end_date=datetime.strptime(end_date, "%Y-%m-%d"),
            public_private=public_private,
            niche=niche,
            goal=goal,
            status=status
        )

        try:
            db.session.add(new_campaign)
            db.session.commit()
            return redirect(url_for('view_campaigns'))
        except Exception as e:
            db.session.rollback()
            print(str(e))
            return render_template('error.html', message="Failed to create campaign")

    return render_template('create_campaign.html')

@app.route("/campaigns/<int:id>/update", methods=["GET", "POST"])
@login_required
def update_campaign(id):
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    campaign = Campaign.query.filter_by(id=id, sponsor_email=current_user.email).first()

    if not campaign:
        return render_template('error.html', message="Campaign not found or you do not have permission to update this campaign")

    if request.method == "POST":
        data = request.form
        campaign_name = data.get("campaign_name")
        description = data.get("description")
        budget = data.get("budget")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        public_private = data.get("public_private")
        niche = data.get("niche")
        goal = data.get("goal")
        status = data.get("status")

        if not campaign_name or not description or not public_private or not budget or not start_date or not end_date or not goal or not niche or not status:
            return render_template('error.html', message="All fields are required")
        

        campaign.campaign_name = campaign_name
        campaign.description = description
        campaign.budget = budget
        campaign.start_date = datetime.strptime(start_date, "%Y-%m-%d")
        campaign.end_date = datetime.strptime(end_date, "%Y-%m-%d")
        campaign.public_private = public_private
        campaign.niche = niche
        campaign.goal = goal
        campaign.status = status

        try:
            db.session.commit()
            return redirect(url_for('view_campaigns'))
        except Exception as e:
            db.session.rollback()
            print(str(e))
            return render_template('error.html', message="Failed to update campaign")

    return render_template('update_campaign.html', campaign=campaign)

@app.route("/campaigns/<int:id>/delete", methods=["POST"])
@login_required
def delete_campaign(id):
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    campaign = Campaign.query.filter_by(id=id, sponsor_email=current_user.email).first()

    if not campaign:
        return render_template('error.html', message="Campaign not found or you do not have permission to delete this campaign")

    try:
        db.session.delete(campaign)
        db.session.commit()
        return redirect(url_for('view_campaigns'))
    except Exception as e:
        db.session.rollback()
        return render_template('error.html', message="Failed to delete campaign")


@app.route("/view_campaigns")
@login_required
def view_campaigns():
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    campaigns = Campaign.query.filter_by(sponsor_email=current_user.email).all()
    return render_template('view_campaigns.html', campaigns=campaigns)
@app.route("/ads", methods=["GET", "POST"])
@login_required
def manage_ads():
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")


    user = UserSponsor.query.filter_by(email=current_user.email).first()
    campaigns = Campaign.query.filter_by(sponsor_email=user.email).all()

    if request.method == "POST":
        data = request.form
        sponsor_email = user.email
        campaign_name = data.get("campaign_name")  
        ad_name = data.get("ad_name")
        description = data.get("description")
        niche = data.get("niche")
        goal = data.get("goal")
        budget = data.get("budget")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        public_private = data.get("public_private")
        status = data.get("status")
        if not campaign_name or not ad_name or not description or not niche or not goal or not budget or not start_date or not end_date or not public_private or not status:
            return render_template('error.html', message="All fields are required")

        new_ads = Ads(
            campaign_name=campaign_name,  
            ad_name=ad_name,
            description=description,
            niche=niche,
            goal=goal,
            budget=budget,
            start_date=datetime.strptime(start_date, "%Y-%m-%d"),
            end_date=datetime.strptime(end_date, "%Y-%m-%d"),
            status=status,
            public_private=public_private,
            sponsor_email=sponsor_email
        )

        try:
            db.session.add(new_ads)
            db.session.commit()
            return redirect(url_for('view_ads'))
        except Exception as e:
            db.session.rollback()
            print(str(e))
            return render_template('error.html', message="Failed to create ad")

    return render_template('create_ad.html', campaigns=campaigns)


@app.route("/ads/<int:id>/update", methods=["GET", "POST"])
@login_required
def update_ad(id):
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    ad = Ads.query.filter_by(id=id, sponsor_email=current_user.email).first()

    if not ad:
        return render_template('error.html', message="Ad not found or you do not have permission to update this ad")

    if request.method == "POST":
        data = request.form
        campaign_name = data.get("campaign_name")
        ad_name = data.get("ad_name")
        description = data.get("description")
        niche = data.get("niche")
        goal = data.get("goal")
        budget = data.get("budget")
        start_date = data.get("start_date")
        end_date = data.get("end_date")
        status = data.get("status")
        public_private = data.get("public_private")

        if not campaign_name or not ad_name or not description or not niche or not goal or not budget or not start_date or not end_date or not status or not public_private:
            return render_template('error.html', message="All fields are required")

        ad.campaign_name = campaign_name
        ad.ad_name = ad_name
        ad.description = description
        ad.niche = niche
        ad.goal = goal
        ad.budget = budget
        ad.start_date = datetime.strptime(start_date, "%Y-%m-%d")
        ad.end_date = datetime.strptime(end_date, "%Y-%m-%d")
        ad.status = status
        ad.public_private = public_private

        try:
            db.session.commit()
            return redirect(url_for('view_ads'))
        except Exception as e:
            db.session.rollback()
            print(str(e))
            return render_template('error.html', message="Failed to update ad")

    return render_template('update_ads.html', ad=ad)


@app.route("/ads/<int:id>/delete", methods=["POST"])
@login_required
def delete_ad(id):
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    ad = Ads.query.filter_by(id=id, sponsor_email=current_user.email).first()

    if not ad:
        return render_template('error.html', message="Ad not found or you do not have permission to delete this ad")

    try:
        db.session.delete(ad)
        db.session.commit()
        return redirect(url_for('view_ads'))
    except Exception as e:
        db.session.rollback()
        return render_template('error.html', message="Failed to delete ad")
    
@app.route("/view_ads", methods=["GET", "POST"])
@login_required
def view_ads():
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    ads = Ads.query.filter_by(sponsor_email=current_user.email).all()
    return render_template('view_ads.html', ads=ads)

@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():
    user = User.query.filter_by(email=current_user.email).first()
    if user.role == "Sponsor":
        profile_details = UserSponsor.query.filter_by(email=current_user.email).first()
    else:
        profile_details = UserInfluncer.query.filter_by(email=current_user.email).first()

    if request.method == "POST":
        data = request.form
        print("Form data received:", data)  

        city = data.get("city")

        if user.role == "Sponsor":
            company_name = data.get("company_name")
            industry = data.get("industry")
            type_firm = data.get("type_firm")
            valuation_firm = data.get("valuation_firm")
            total_budget_campaigns = data.get("total_budget_campaigns")

            if not company_name or not city or not industry or not type_firm or not valuation_firm or not total_budget_campaigns:
                print("Missing fields for Sponsor")  
                return render_template('error.html', message="All fields are required")

            profile_details.company_name = company_name
            profile_details.city = city
            profile_details.industry = industry
            profile_details.type_firm = type_firm
            profile_details.valuation_firm = valuation_firm
            profile_details.total_budget_campaigns = total_budget_campaigns

        elif user.role == "Influncer":
            influncer_name = data.get("influncer_name")
            platform_famous_name = data.get("platform_famous_name")
            number_followers = data.get("number_followers")
            niche = data.get("niche")
            min_fee = data.get("min_fee")

            if not influncer_name or not city or not platform_famous_name or not number_followers or not niche or not min_fee:
                print("Missing fields for Influncer")  
                return render_template('error.html', message="All fields are required")

            profile_details.influncer_name = influncer_name
            profile_details.city = city
            profile_details.platform_famous_name = platform_famous_name
            profile_details.number_followers = number_followers
            profile_details.niche = niche
            profile_details.min_fee = min_fee

        try:
            db.session.commit()
            flash("Profile updated successfully", "success")
            return redirect(url_for('profile'))
        except Exception as e:
            db.session.rollback()
            flash("Failed to update profile", "danger")
            print("Error during commit:", e)  

    return render_template('profile.html', profile_details=profile_details)

@app.route("/request_ad/<int:ad_id>", methods=["POST"])
@login_required
def request_ad(ad_id):
    if current_user.role != 'Influncer':
        return render_template('error.html', message="Access denied")

    ad = Ads.query.get(ad_id)
    if not ad:
        return render_template('error.html', message="Ad not found")

    existing_request = AdRequest.query.filter_by(
        ad_id=ad.id, influencer_email=current_user.email
    ).first()

    if existing_request:
        return render_template('error.html', message="Request already sent")

    new_request = AdRequest(
    ad_id=ad.id,
    influencer_email=current_user.email,
    sponsor_email=ad.sponsor_email
    )

    try:
        db.session.add(new_request)
        db.session.commit()
        return render_template('success.html', message="Request sent")
    except Exception as e:
        db.session.rollback()
        return render_template('error.html', message="Failed to send request")


@app.route("/manage_requests", methods=["GET"])
@login_required
def manage_requests():
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    requests = AdRequest.query.filter_by(sponsor_email=current_user.email).all()
    return render_template('manage_requests.html', requests=requests)


@app.route("/update_request/<int:request_id>", methods=["POST"])
@login_required
def update_request(request_id):
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    ad_request = AdRequest.query.get(request_id)
    if not ad_request:
        return render_template('error.html', message="Request not found")

    status = request.form.get("status")
    if status not in ["accepted", "rejected"]:
        return render_template('error.html', message="Invalid status")

    ad_request.status = status

    try:
        db.session.commit()
        return redirect(url_for('manage_requests'))
    except Exception as e:
        db.session.rollback()
        return render_template('error.html', message="Failed to update request")
    
@app.route("/get_request_status", methods=["GET"])
@login_required
def get_request_status():
    if current_user.role != 'Influncer':
        return render_template('error.html', message="Access denied")

    requests = AdRequest.query.filter_by(influencer_email=current_user.email).all()
    return jsonify({"requests": [{"ad_id": req.ad_id, "status": req.status} for req in requests]})

@app.route("/my_requests", methods=["GET"])
@login_required
def my_requests():
    if current_user.role != 'Influncer':
        return render_template('error.html', message="Access denied")

    requests = db.session.query(AdRequest, Ads.ad_name).join(Ads, AdRequest.ad_id == Ads.id).filter(AdRequest.influencer_email == current_user.email).all()
    return render_template('my_requests.html', requests=requests)



@app.route("/send_request/<int:ad_id>", methods=["GET"])
@login_required
def send_request_page(ad_id):
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    ad = Ads.query.get(ad_id)
    if not ad:
        return render_template('error.html', message="Ad not found")

    niches = db.session.query(UserInfluncer.niche).distinct().all()
    selected_niche = request.args.get('niche')
    if selected_niche:
        influencers = UserInfluncer.query.filter_by(niche=selected_niche).all()
    else:
        influencers = UserInfluncer.query.all()

    return render_template('send_request.html', ad=ad, niches=niches, influencers=influencers, selected_niche=selected_niche)

@app.route("/send_request/<int:ad_id>/<string:influencer_email>", methods=["POST"])
@login_required
def send_request(ad_id, influencer_email):
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    ad = Ads.query.get(ad_id)
    if not ad:
        return render_template('error.html', message="Ad not found")

    existing_request = AdRequest2.query.filter_by(
        ad_id=ad.id, sponsor_email=current_user.email, influencer_email=influencer_email
    ).first()

    if existing_request:
        return render_template('error.html', message="Request already sent")

    new_request = AdRequest2(
        ad_id=ad.id,
        sponsor_email=current_user.email,
        influencer_email=influencer_email,
        requested_budget=ad.budget
    )

    try:
        db.session.add(new_request)
        db.session.commit()
        return render_template('success.html', message="Request sent")
    except Exception as e:
        db.session.rollback()
        return render_template('success.html', message="Request sent")

@app.route("/manage_influencer_requests", methods=["GET", "POST"])
@login_required
def manage_influencer_requests():
    if current_user.role != 'Influncer':
        return render_template('error.html', message="Access denied")

    requests = AdRequest2.query.filter_by(influencer_email=current_user.email).all()

    if request.method == "POST":
        request_id = request.form.get("request_id")
        action = request.form.get("action")
        proposed_budget = request.form.get("proposed_budget")

        ad_request = AdRequest2.query.get(request_id)
        if not ad_request:
            return render_template('error.html', message="Request not found")

        if action == "accept":
            ad_request.status = "accepted"
        elif action == "reject":
            ad_request.status = "rejected"
        elif action == "propose":
            ad_request.status = "proposed"
            ad_request.proposed_budget = proposed_budget

        try:
            db.session.commit()
            return redirect(url_for('manage_influencer_requests'))
        except Exception as e:
            db.session.rollback()
            return render_template('error.html', message="Failed to update request")

    return render_template('manage_influencer_requests.html', requests=requests)

@app.route("/manage_sponsor_responses", methods=["GET", "POST"])
@login_required
def manage_sponsor_responses():
    if current_user.role != 'Sponsor':
        return render_template('error.html', message="Access denied")

    requests = AdRequest2.query.filter_by(sponsor_email=current_user.email).all()

    if request.method == "POST":
        request_id = request.form.get("request_id")
        action = request.form.get("action")

        ad_request = AdRequest2.query.get(request_id)
        if not ad_request:
            return render_template('error.html', message="Request not found")

        if action == "accept":
            ad_request.status = "final_accepted"
        elif action == "reject":
            ad_request.status = "final_rejected"

        try:
            db.session.commit()
            return redirect(url_for('manage_sponsor_responses'))
        except Exception as e:
            db.session.rollback()
            return render_template('error.html', message="Failed to update request")

    return render_template('manage_sponsor_responses.html', requests=requests)



import matplotlib.pyplot as plt
import io
import base64

@app.route("/admin_overview")
@login_required
def admin_overview():
    if current_user.email != ADMIN_EMAIL:
        return render_template ('error.html', message="Access denied")

    influencer_to_sponsor_requests = AdRequest.query.all()
    sponsor_to_influencer_requests = AdRequest2.query.all()

    total_users = User.query.count()
    total_campaigns = Campaign.query.count()

    fig, ax = plt.subplots()
    ax.bar(["Users", "Campaigns"], [total_users, total_campaigns])
    ax.set_ylabel('Count')
    ax.set_title('Total Users and Campaigns')

    buf = io.BytesIO()
    fig.savefig(buf, format='png')
    buf.seek(0)
    image_base64 = base64.b64encode(buf.getvalue()).decode('utf-8')

    return render_template('admin_overview.html', 
                           influencer_to_sponsor_requests=influencer_to_sponsor_requests,
                           sponsor_to_influencer_requests=sponsor_to_influencer_requests,
                           image_base64=image_base64)


if __name__ == "__main__":
    app.run(debug=True)
