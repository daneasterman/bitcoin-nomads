import os
from flask import Flask, render_template, request
from flask_assets import Bundle, Environment
from pyairtable import Table
from pyairtable.formulas import match, FIND, FIELD, LOWER, STR_VALUE, OR
from collections import OrderedDict
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

env_config = os.getenv("PROD_APP_SETTINGS", "config.DevelopmentConfig")
app.config.from_object(env_config)

css_bundle = Bundle('css/globals.css',
										'css/nav.css',
										'css/hero.css',
										'css/categories.css',
										'css/search.css',
										'css/portfolio.css',										
										'css/footer.css',
										filters='cssmin', output='css/styles.css')

assets = Environment(app)
assets.register('main_styles', css_bundle)

AIRTABLE_SECRET_TOKEN = os.getenv("AIRTABLE_SECRET_TOKEN")
AIRTABLE_BASE_ID = os.getenv("AIRTABLE_BASE_ID")
TABLE_NAME = "listings"
TABLE = Table(AIRTABLE_SECRET_TOKEN, AIRTABLE_BASE_ID, TABLE_NAME)

def get_categories():
	all_latest_records = TABLE.all(sort=["-Created"])
	all_cats = [rec["fields"]["Location"] for rec in all_latest_records]
	unique_cats = list(OrderedDict.fromkeys(all_cats))
	return unique_cats

@app.route("/")
def index():
	listings = TABLE.all(sort=["-Created"])
	return render_template("base.html", listings=listings, categories=get_categories())

@app.route("/location/<cat>")
def filter_by_category(cat):
	formula = match({"Location": cat})
	filtered_listings = TABLE.all(sort=["-Created"], formula=formula)
	return render_template("base.html",
												listings=filtered_listings, 
												categories=get_categories(), 
												cat_url=cat)

def search_formula():
	query = request.args.get('search')
	title_query = FIND(LOWER(STR_VALUE(query)), LOWER(FIELD('Title')))
	location_query = FIND(LOWER(STR_VALUE(query)), LOWER(FIELD('Location')))
	description_query = FIND(LOWER(STR_VALUE(query)), LOWER(FIELD('Description')))
	full_query = OR(title_query, location_query, description_query)
	return full_query

@app.route("/search/", methods=["GET"])
def run_search():
	search_records = TABLE.all(formula=search_formula())
	return render_template("portfolio.html", listings=search_records)