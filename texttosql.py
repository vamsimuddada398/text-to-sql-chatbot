from langchain.utilities import SQLDatabase
from langchain_core.prompts import PromptTemplate,PromptTemplate
from langchain_huggingface import ChatHuggingFace,HuggingFaceEndpoint,HuggingFaceEmbeddings
from langchain.chains.sql_database.query import create_sql_query_chain
from langchain_core.runnables import RunnablePassthrough
from langchain_core.output_parsers import StrOutputParser
from dotenv import load_dotenv
load_dotenv()
host="localhost"
port=3306
user="root"
password="root"
dbname="vamsi"
#connect to my database
mysql_uri=f"mysql+pymysql://{user}:{password}@{host}:{port}/{dbname}"
db=SQLDatabase.from_uri(mysql_uri,sample_rows_in_table_info=2)
llm=HuggingFaceEndpoint(repo_id="meta-llama/Meta-Llama-3.1-70B-Instruct",task="text-generation")
model=ChatHuggingFace(llm=llm)
def get_schema(db):
    schema=db.get_table_info()
    return schema
schema=get_schema(db)
query=input('enter the query:')
parser=StrOutputParser()
prompt=PromptTemplate(template='''you are an expert sql expert.you are given an sql database schema below:{schema}.Write the sql query that would answer to the user question:{query}
                          Remember : Only provide me the sql queries dont include anything else.Provide me sql query in a single line dont add line breaks.''')
sql_chain=(RunnablePassthrough().assign(schema=lambda _:schema) | prompt | model.bind(stop=["\nSQLresult:"]) | parser )
res=sql_chain.invoke({'query':query})
#print(res)
import re
question=re.search(r"(SELECT\b[\s\S]*)",res,re.DOTALL|re.IGNORECASE)
final_query=question.group(1).strip()
print("Generated SQL Query:",final_query)
result=db.run(final_query)
print("Query Result:",result)



