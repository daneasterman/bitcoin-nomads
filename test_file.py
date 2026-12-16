from flask import request
from pyairtable.formulas import FIND, FIELD, LOWER, STR_VALUE, OR

def search_formula():
	query = request.args.get('search')
	title_query = FIND(LOWER(STR_VALUE(query)), LOWER(FIELD('Title')))
	location_query = FIND(LOWER(STR_VALUE(query)), LOWER(FIELD('Location')))
	description_query = FIND(LOWER(STR_VALUE(query)), LOWER(FIELD('Description')))
	full_query = OR(title_query, location_query, description_query)
	return full_query