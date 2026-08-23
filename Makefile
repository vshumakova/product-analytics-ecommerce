install:
	pip install -r requirements.txt

test:
	pytest -q

dashboard:
	streamlit run dashboard/app.py

notebook:
	jupyter notebook notebooks/executive_product_analysis.ipynb
