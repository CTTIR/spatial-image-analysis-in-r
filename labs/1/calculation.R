x <- c(0,1,6,8,7,4,7,9,6,2,0)
cut <- 2:8
count <- function(z) sum(diff(c(FALSE,x >= z)) == 1)
out <- data.frame(Level = cut,
  Pixels = vapply(cut,function(z) sum(x >= z),integer(1)),
  Objects = vapply(cut,count,integer(1)))
stopifnot(count(4) == 1, count(5) == 2)
print(out)
write.csv(out,"B1.csv",row.names=FALSE)
