ref <- rep(1:2,each=4)
labels <- list(rep(1,8),c(1,1,2,2,3,3,3,3),ref)
compare <- function(x) {
  m <- table(ref,x) > 0
  c(Count = ncol(m), Split = sum(rowSums(m)>1),
    Merged = sum(colSums(m)>1))
}
out <- data.frame(Reading=1:3,t(vapply(labels,compare,numeric(3))))
stopifnot(out$Merged[1]==1,out$Split[2]==1,out$Count[3]==2)
print(out)
write.csv(out,"B2.csv",row.names=FALSE)
