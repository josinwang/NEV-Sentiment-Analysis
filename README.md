# 主要文件夹介绍

## **DataSource**

实验数据源相关的文件夹。用于数据源采集和原始数据的存储。

1. 子目录按照数据类型为汽车视频（Videos）、评论（Comments）和品牌/车型（Cars）。 
2. 次级目录Main/MainScripts为关键代码存放目录，包括数据源的采集、预处理和数据库导入（基于DuckDB）。 
3. 次级目录Data/CommentFiles/VideoFiles存放原始数据（CSV）。考虑到数据合规性，当前GIT目录下仅保留部分示例。 
4. 次级目录Logs为数据采集过程中的日志存储文件夹。

## **DataBase**

实验数据库文件夹。包括数据库文件、Python和SQL代码。

1. 子目录（DB）包含数据库文件（car_comment.db），存储原始数据导入和清理结果，以及实验数据集等；
    - 考虑到数据合规性，当前GIT版本数据库文件已做了清理，仅保留数据表定义和结构（如需原始数据集，请私信联系）。 
2. Python代码主要包含数据库连接和SQL执行的通用方法；SQL代码包含了数据表创建、修改，以及部分数据清理等。 

## **DataAnalysis**

实验过程数据分析文件夹。包括有效评论识别、细粒度情感分类和可视化展示的过程和代码。

1. 有效评论识别目录（Availability）包含实验数据集（Data）、主要代码（Main）和模型目录（Model）；
    - 考虑到数据合规性，Data/Eval目录下仅保留部分示例（如需原始数据集，请私信联系）；
    - Data/Metrix目录下包含完整的BERT模型训练和测试评估指标；
    - Model目录下包含原始Bert模型文件和训练后的保存文件。
2. 细粒度情感分类目录（Sentimental）包含实验数据集(Data)、主要代码（Main）和日志（Logs）；
    - Data/Source目录下包含原始数据集示例（如需原始数据集，请私信联系）；
    - Data/Prompt目录下存放调用LLM模型的提示词，包含多个版本；
    - Data/Output目录下存放LLM模型的返回结果示例（CSV和JSON）；
    - Main目录下为调用LLM模型的核心代码和配置文件。
3. 可视化展示目录（Visibility）包含报表数据分析和展示的Python和SQL代码；
    - 数据分析和SQL代码均基于DataBase目录下的数据库文件（car_comment.db）。