import os
import pandas as pd

def load_ccat50_dataset(base_dir='reuter+50+50'):
    def load_split(split):
        split_path = os.path.join(base_dir, split)
        data = []
        authors = sorted(os.listdir(split_path))

        for author in authors:
            author_path = os.path.join(split_path, author)
            if not os.path.isdir(author_path):
                continue
            for filename in os.listdir(author_path):
                if filename.endswith('.txt'):
                    file_path = os.path.join(author_path, filename)
                    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                        text = f.read()
                        data.append({'text': text, 'author': author})
        return pd.DataFrame(data)

    df_train = load_split('C50train')
    df_test = load_split('C50test')
    
    return df_train, df_test
