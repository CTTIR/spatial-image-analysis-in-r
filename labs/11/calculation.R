xy <- cbind(c(0,1,2,7), c(0,0,1,1))
D <- as.matrix(dist(xy))
diag(D) <- Inf
out <- data.frame(Radius = c(1,1.5,2.5,5.5))
out$Edges <- sapply(out$Radius, function(r) sum(D <= r)/2)
out$Isolated <- sapply(out$Radius, function(r) sum(rowSums(D <= r)==0))
print(out)
write.csv(out, "calculation.csv", row.names = FALSE)
