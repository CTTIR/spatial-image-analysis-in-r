g <- c(1,1,2,2)
n <- c(10,90,40,40)
m <- c(2,6,5,5)
out <- data.frame(Group=1:2, Image=as.numeric(tapply(m,g,mean)),
  Object=as.numeric(tapply(m*n,g,sum)/tapply(n,g,sum)))
stopifnot(diff(out$Image)>0,diff(out$Object)<0)
print(out)
write.csv(out,"B6.csv",row.names=FALSE)
