group <- c(1,1,2,2)
fields <- c(6,1,1,6)
score <- c(8,2,9,3)
out <- data.frame(Group = 1:2, Equal = as.numeric(tapply(score,group,mean)),
                  Pooled = as.numeric(tapply(score*fields,group,sum)/tapply(fields,group,sum)))
print(out)
write.csv(out, "calculation.csv", row.names = FALSE)
