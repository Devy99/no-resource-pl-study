rm(list=ls())

if (!require("exact2x2")) install.packages("exact2x2")
if (!require("xtable")) install.packages("xtable")
if (!require("effsize")) install.packages("effsize")
if (!require("nortest")) install.packages("nortest")

library(exact2x2)
library(xtable)
library(effsize)
library(nortest)

data<-read.csv("code_generation_results.csv")

res=list(technique1 = c(), technique2 = c(), lng = c(), model1 = c(), model2 = c(), benchmark = c(), p.value = c(), OR = c())

languages=c('gleam', 'moonbit')
models=c('Qwen2.5-Coder-32B-Base', 'Qwen3-8B-Base')
techniques=c('finetuning', 'pretraining')
benchmarks=c('humaneval', 'mbpp', 'mceval_hard')

for (model in models) {
    for (lng in languages) {
        for (benchmark in benchmarks) {
            for (technique1 in techniques) {
                for (technique2 in techniques) {

                    if (model == 'Qwen2.5-Coder-32B-Base') {
                        comparison_model = 'Qwen2.5-Coder-32B-Instruct'
                    } else if (model == 'Qwen3-8B-Base') {
                        comparison_model = 'Qwen3-32B'
                    }

                    # Assume technique1 is always finetuning and technique2 is always pretraining
                    if (technique1 != 'finetuning') {
                        next
                    }
                    if (technique2 != 'pretraining') {
                        next
                    }

                    if (technique1 != technique2 & !any(res$technique1 == technique2 & res$technique2 == technique1 & res$lng == lng & res$model == model & res$benchmark == benchmark)) {
                        technique1_pass=data[which(data["language"]==lng & data["benchmark"]==benchmark & data["model"]==comparison_model & data["technique"]==technique1),]$passed
                        technique2_pass=data[which(data["language"]==lng & data["benchmark"]==benchmark & data["model"]==model & data["technique"]==technique2),]$passed

                        print(paste("Comparing", technique1, "vs", technique2, "on", lng, "with model1: ", model, " and model2: ", comparison_model, " for benchmark: ", benchmark))
                        
                        # Print the length of the vectors
                        if (length(unique(technique1_pass)) < 2 | length(unique(technique2_pass)) < 2) {
                            print(paste("Skipping comparison for", technique1, "vs", technique2, "on", lng, "with model", model, "and benchmark", benchmark, "because one vector has only one level"))

                            contingency_matrix <- table(technique1_pass, technique2_pass)
                            print(contingency_matrix)
                            next
                        }

                        # McNemar test
                        mn=mcnemar.exact(technique1_pass,technique2_pass)

                        contingency_matrix <- table(technique1_pass, technique2_pass)
                        b = contingency_matrix[1, 2]
                        c = contingency_matrix[2, 1]
                        estimate = b / c

                        # Apply correction for zero counts
                        if (mn$parameter == 0) {
                            print(paste("Contingency table for", technique1, "vs", technique2, "on", lng, "with model", model, "and benchmark", benchmark))
                            print(contingency_matrix)

                            b = contingency_matrix[1, 2] + 0.5
                            c = contingency_matrix[2, 1] + 0.5
                            estimate = b / c

                            print(paste("Adjusted estimate:", estimate))

                        }

                        p.value=mn$p.value
                        or=estimate
                        
                        res$technique1=c(res$technique1,technique1)
                        res$technique2=c(res$technique2,technique2)
                        res$lng=c(res$lng,lng)
                        res$model1=c(res$model1,comparison_model)
                        res$model2=c(res$model2,model)
                        res$benchmark=c(res$benchmark,benchmark)
                        res$p.value=c(res$p.value,p.value)
                        res$OR=c(res$OR,or)
                    }
                    
                }
            }

            # Adjust p-values for model, language, and benchmark
            #res$p.value[which(res$model1 == comparison_model & res$model2 == model & res$lng == lng & res$benchmark == benchmark)]= p.adjust(res$p.value[which(res$model1 == comparison_model & res$model2 == model & res$lng == lng & res$benchmark == benchmark)], method = "BH")
        }
    }
}

res=data.frame(res)
res=res[order(res$technique1, res$technique2, res$lng, match(res$model2, c('Qwen2.5-Coder-32B-Base', 'Qwen3-8B-Base'))),]

write.csv(res, file = "rq2_pt_vs_finetuning.csv")