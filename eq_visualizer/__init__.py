"""
Standalone Equation System Visualization Engine.

Architecture:
1. lexicon.py: Pre-integrated symbol meaning guesses, contextual domain detection,
   and interactive explanation synthesis for any symbol, term, equation, or concept.
2. engine.py: Exact Q-rationalized polynomial parsing, denominator clearing with
   Q != 0 domain guards, lexicographic (lex) Gröbner basis & elimination chain,
   critical mathematical diagnostics, GeoGebra 3D compiler, and Plotly grid sampler.
3. main.py: Decoupled FastAPI service serving the SnowUI frontend and JSON API.
"""

__version__ = "1.0.0"
