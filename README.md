# Factory Reallocation & Shipping Optimization Recommendation System (Nassau Candy Distributor)

End-to-end decision intelligence system for Nassau Candy Distributor (10,194 orders, 15 products, 5 factories, 0 missing values/duplicates).
- **Route Clustering:** K-Means best K=2 (silhouette score 0.5289), separating lower-volume routes from high-volume congested routes.
- **Lead-Time Models:** Linear Regression, Random Forest Regressor, and Gradient Boosting Regressor evaluated using RMSE, MAE, and R².
- **Optimization:** Scenario simulation and ranked factory reassignment recommendations balancing lead-time reduction and profit sensitivity.

## Live App
- Streamlit Web App: https://<your-app-name>.streamlit.app
