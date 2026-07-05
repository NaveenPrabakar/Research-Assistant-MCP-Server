# Temporary for now, will be replaced by redis or a database in the future
sessions = {}    # docId -> {"index":..., "records":...}
dataframes = {}  # dataId -> DataFrame
models = {}      # modelId -> fitted model instance
reportNotes = []  # list of {"section": str, "content": str}

def preview(df):
    return f"{len(df)} rows x {len(df.columns)} cols: {list(df.columns)}"