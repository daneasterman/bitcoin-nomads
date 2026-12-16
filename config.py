import os
from dotenv import load_dotenv
load_dotenv()

class Config:
	DEBUG = False
	DEVELOPMENT = False
	CSRF_ENABLED = True
	ASSETS_DEBUG = False

	# Not needed for now:
	# STRIPE_PUBLISHABLE_KEY = os.getenv("LIVE_STRIPE_PUBLISHABLE_KEY")
	# STRIPE_SECRET_KEY =  os.getenv("LIVE_STRIPE_SECRET_KEY")

class ProductionConfig(Config):
	pass

class DevelopmentConfig(Config):	
	DEBUG = True
	DEVELOPMENT = True
	TEMPLATES_AUTO_RELOAD = True
	ASSETS_DEBUG = True
	
	# Not needed for now:
	# STRIPE_PUBLISHABLE_KEY = os.getenv("TEST_STRIPE_PUBLISHABLE_KEY")
	# STRIPE_SECRET_KEY =  os.getenv("TEST_STRIPE_SECRET_KEY")
