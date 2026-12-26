from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from flask_bcrypt import Bcrypt
from flask_marshmallow import Marshmallow
from datetime import datetime

db = SQLAlchemy()
bcrypt = Bcrypt()
ma = Marshmallow()


class User(db.Model):
    __tablename__ = "user"

    email = Column(Text, primary_key=True, nullable=False)
    password = Column(Text, nullable=False)
    role = Column(Text, nullable=False)
    flagged = Column(Integer, nullable=False)

    def __init__(self, email, password, role, flagged=False):
        
        self.email = email
        self.password = bcrypt.generate_password_hash(password).decode("utf-8")
        self.role = role
        self.flagged = False
    @property
    def is_active(self):
        # Here you can add your logic to determine if the user is active
        # For simplicity, returning True, assuming all users are active by default
        return True

    @property
    def is_authenticated(self):
        return True

    @property
    def is_anonymous(self):
        return False

    def get_id(self):
        return self.email

class UserSponsor(db.Model):
    __tablename__ = "sponsor_user"

    email = Column(Text, ForeignKey("user.email"), primary_key=True, nullable=False)
    company_name = Column(Text, nullable=False)
    city = Column(Text)
    industry = Column(Text, nullable=False)
    type_firm = Column(Text, nullable=False)
    valution_firm = Column(Text, nullable=False)
    total_budget_campaigns = Column(Integer, nullable=False)
    last_loggedin = Column(DateTime, nullable=False)
    flagged = Column(Boolean, default=False)  # Added flagged column
    user = relationship('User', backref='sponsor_user', lazy=True)
    campaigns = relationship('Campaign', backref='sponsor_user', lazy=True)

    def __init__(self, email, company_name, city, industry, type_firm, valution_firm, total_budget_campaigns, last_loggedin, flagged=False):
        self.email = email
        self.company_name = company_name
        self.city = city
        self.industry = industry
        self.type_firm = type_firm
        self.valution_firm = valution_firm
        self.total_budget_campaigns = total_budget_campaigns
        self.last_loggedin = last_loggedin
        self.flagged = False
class UserInfluncer(db.Model):
    __tablename__ = "influncer_user"

    email = Column(Text, ForeignKey("user.email"), primary_key=True, nullable=False)
    influncer_name = Column(Text, nullable=False)
    city = Column(Text)
    platform_famous_name = Column(Text, nullable=False)
    number_followers = Column(Integer, nullable=False)
    niche = Column(Text, nullable=False)
    min_fee = Column(Integer, nullable=False)
    last_loggedin = Column(DateTime, nullable=False)
    flagged = Column(Boolean, default=False)  # Added flagged column
    user = relationship('User', backref='influencer_user', lazy=True)    # user = relationship('User', backref='influncer_user', lazy=True) 

    # ads = relationship('Ads', backref='influncer_user', lazy=True)

    def __init__(self, email, influncer_name, city, platform_famous_name, number_followers, niche, min_fee, last_loggedin, flagged=False):
        self.email = email
        self.influncer_name = influncer_name
        self.city = city
        self.platform_famous_name = platform_famous_name
        self.number_followers = number_followers
        self.niche = niche
        self.min_fee = min_fee
        self.last_loggedin = last_loggedin
        self.flagged = False

class UserSponsorSchema(ma.Schema):
    class Meta:
        fields = ("email", "company_name", "password", "city", "role", "industry", "type_firm", "valution_firm", "total_budget_campaigns", "flagged", "last_loggedin")

user_sponsor_schema = UserSponsorSchema()
users_sponsor_schema = UserSponsorSchema(many=True)

class UserInfluncerSchema(ma.Schema):
    class Meta:
        fields = ("email", "influncer_name", "password", "city", "platform_famous_name", "number_followers", "niche", "role", "min_fee", "flagged", "last_loggedin")

user_influncer_schema = UserInfluncerSchema()
users_influncer_schema = UserInfluncerSchema(many=True)

class Campaign(db.Model):
    __tablename__ = "campaign"

    id = Column(Integer, primary_key=True)
    campaign_name = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    budget = Column(Integer, nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    status = Column(Text, nullable=False)
    public_private = Column(Text, nullable=False)
    niche = Column(Text, nullable=False)
    goal = Column(Text, nullable=False)
    sponsor_email = Column(Text, ForeignKey('sponsor_user.email'), nullable=False)
    flagged = Column(Boolean, default=False)  # Added flagged column
    ads = relationship('Ads', backref='campaign', lazy=True)

    def __init__(self, sponsor_email, campaign_name, niche, goal, description, budget, start_date, public_private, end_date, status, flagged=False):
        self.sponsor_email = sponsor_email
        self.campaign_name = campaign_name
        self.description = description
        self.budget = budget
        self.start_date = start_date
        self.end_date = end_date
        self.public_private = public_private
        self.niche = niche
        self.goal = goal
        self.flagged = False
        self.status = status

class CampaignSchema(ma.Schema):
    class Meta:
        fields = ("id", "sponsor_email", "campaign_name", "niche", "goal", "description", "budget", "public_private", "start_date", "end_date", "flagged", "status")

campaign_schema = CampaignSchema()
campaigns_schema = CampaignSchema(many=True)

class Ads(db.Model):
    __tablename__ = "ads"

    id = Column(Integer, primary_key=True)
    campaign_name = Column(Text, ForeignKey('campaign.campaign_name'), nullable=False)
    ad_name = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    budget = Column(Integer, nullable=False)
    start_date = Column(DateTime, nullable=False)
    end_date = Column(DateTime, nullable=False)
    niche = Column(Text, nullable=False)
    goal = Column(Text, nullable=False)
    status = Column(Text, nullable=False)
    public_private = Column(Text, nullable=False)
    flagged = Column(Boolean, default=False)
    sponsor_email = Column(Text, ForeignKey('sponsor_user.email'), nullable=False)
    # influncer_email = Column(Text, ForeignKey('influncer_user.email'), nullable=False)

    def __init__(self, campaign_name, ad_name, description, public_private, niche, goal, budget, start_date, end_date, status, sponsor_email, flagged=False):
        self.campaign_name = campaign_name
        self.ad_name = ad_name
        self.description = description
        self.budget = budget
        self.start_date = start_date
        self.end_date = end_date
        self.niche = niche
        self.goal = goal
        self.status = status
        self.public_private = public_private
        self.sponsor_email = sponsor_email
        self.flagged = False
        # self.influncer_email = influncer_email

class AdsSchema(ma.Schema):
    class Meta:
        fields = ("id", "campaign_name", "public_private", "ad_name", "niche", "goal", "description", "budget", "start_date", "end_date", "status", "flagged", "sponsor_email")

ads_schema = AdsSchema()
ads_schemas = AdsSchema(many=True)

from sqlalchemy.orm import relationship

class AdRequest(db.Model):
    __tablename__ = "ad_request"

    id = Column(Integer, primary_key=True)
    ad_id = Column(Integer, ForeignKey("ads.id"), nullable=False)
    influencer_email = Column(Text, ForeignKey("user.email"), nullable=False)
    sponsor_email = Column(Text, ForeignKey("user.email"), nullable=False)
    status = Column(Text, default="pending")

    ad = relationship("Ads", backref="ad_requests")
    influencer = relationship("User", foreign_keys=[influencer_email])
    sponsor = relationship("User", foreign_keys=[sponsor_email])

    def __init__(self, ad_id, influencer_email, sponsor_email, status="pending"):
        self.ad_id = ad_id
        self.influencer_email = influencer_email
        self.sponsor_email = sponsor_email
        self.status = status



class AdRequestSchema(ma.Schema):
    class Meta:
        fields = ("id", "ad_id", "influencer_email", "sponsor_email", "status")

ad_request_schema = AdRequestSchema()
ad_request_schemas = AdRequestSchema(many=True)

from sqlalchemy import Column, Integer, Text, DateTime, ForeignKey, String

class AdRequest2(db.Model):
    __tablename__ = "ad2_request"

    id = Column(Integer, primary_key=True)
    ad_id = Column(Integer, ForeignKey("ads.id"), nullable=False)
    sponsor_email = Column(Text, ForeignKey("sponsor_user.email"), nullable=False)
    influencer_email = Column(Text, ForeignKey("influncer_user.email"), nullable=False)
    status = Column(String(50), nullable=False, default="pending")
    requested_budget = Column(Integer, nullable=True)
    proposed_budget = Column(Integer, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    ad = relationship("Ads", backref="ad2_requests")  # This line defines the relationship

    def __init__(self, ad_id, sponsor_email, influencer_email, status="pending", requested_budget=None, proposed_budget=None):
        self.ad_id = ad_id
        self.sponsor_email = sponsor_email
        self.influencer_email = influencer_email
        self.status = status
        self.requested_budget = requested_budget
        self.proposed_budget = proposed_budget


class AdRequest2Schema(ma.Schema):
    class Meta:
        fields = ("id", "ad_id", "sponsor_email", "influencer_email", "status", "requested_budget", "proposed_budget", "created_at")

ad_request2_schema = AdRequest2Schema()
ad_request2_schemas = AdRequest2Schema(many=True)


