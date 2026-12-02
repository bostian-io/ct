from pipeline import DataPipeline

pipeline = DataPipeline("data/messy_employee_survey.csv")

pipeline.tell_shape()
pipeline.clean()
pipeline.print_summary()
pipeline.head(50)
pipeline.print_summary()
