id <- c(0,3,3,3,8,8,11)
v <- c(50,6,9,6,7,9,2)
out <- aggregate(cbind(Area = rep(1,6), Signal = v[-1]), list(ID = id[-1]), sum)
out$Mean <- out$Signal/out$Area
print(out)
write.csv(out, "calculation.csv", row.names = FALSE)
