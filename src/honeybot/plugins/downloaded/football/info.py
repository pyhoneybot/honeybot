NAME = "football.py"

ORIGINAL_AUTHORS = ["pyhoneybot contributors"]

ABOUT = """
Given the event and year as parameters, the plugin will return the country
that won the event that year (and the runner-up).
Given the event and country as parameters, the plugin will return how many
times (how many trophies) that country has won the event.
"""

COMMANDS = """
>>> .football <<event>> <<year/country>>
returns a string with all the information
>>> .football <<event>> <<all>>
returns a table with all the winners of all the years

Events: wc (FIFA World Cup), eu (UEFA Euro)
"""
