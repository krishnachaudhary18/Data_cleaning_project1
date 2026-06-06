def generate_imputation_code(column, method):
    """Return a pandas code snippet string to impute a column."""
    if method == "mean":
        return f"df['{column}'] = df['{column}'].fillna(df['{column}'].mean())"
    if method == "median":
        return f"df['{column}'] = df['{column}'].fillna(df['{column}'].median())"
    if method == "mode":
        return f"df['{column}'] = df['{column}'].fillna(df['{column}'].mode().iloc[0])"
    if method == "ffill":
        return f"df['{column}'] = df['{column}'].fillna(method='ffill')"
    if method == "knn":
        return (
            "# KNN imputation using sklearn's KNNImputer\n"
            "from sklearn.impute import KNNImputer\n"
            "imp = KNNImputer(n_neighbors=5)\n"
            "df[['%s']] = imp.fit_transform(df[['%s']])" % (column, column)
        )
    return f"# No imputation rule for {column}"


def generate_duplicate_removal_code(subset=None):
    if subset:
        return f"df = df.drop_duplicates(subset={subset}, keep='first')"
    return "df = df.drop_duplicates(keep='first')"


def generate_outlier_removal_code(column, method='iqr'):
    if method == 'iqr':
        return (
            "q1 = df['%s'].quantile(0.25)\n"
            "q3 = df['%s'].quantile(0.75)\n"
            "iqr = q3 - q1\n"
            "df = df[(df['%s'] >= (q1 - 1.5*iqr)) & (df['%s'] <= (q3 + 1.5*iqr))]" % (column, column, column, column)
        )
    if method == 'isolation_forest':
        return (
            "from sklearn.ensemble import IsolationForest\n"
            "iso = IsolationForest(contamination=0.05, random_state=42)\n"
            "mask = iso.fit_predict(df[[ '%s' ]])==1\n"
            "df = df[mask]" % column
        )
    return "# No outlier removal rule"


def generate_autofix_script(recommendations):
    """Given a list of recommendation dicts, generate a complete pandas script."""
    lines = [
        "import pandas as pd",
        "from pathlib import Path",
        "p = Path('data.csv')",
        "df = pd.read_csv(p)",
    ]
    for r in recommendations:
        typ = r.get('type')
        if typ == 'impute':
            lines.append(generate_imputation_code(r['column'], r['method']))
        if typ == 'drop_duplicates':
            lines.append(generate_duplicate_removal_code(r.get('subset')))
        if typ == 'outlier':
            lines.append(generate_outlier_removal_code(r['column'], r.get('method', 'iqr')))

    lines.append("df.to_csv('data_cleaned.csv', index=False)")
    return '\n'.join(lines)
