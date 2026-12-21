signal <- c(.2,.48,.5,.68,.8,NA)
threshold <- c(.40,.48,.50,.51,.70)
n <- vapply(threshold,function(t) sum(signal>=t,na.rm=TRUE),integer(1))
out <- data.frame(Cut=threshold, Positive=n, Observed=n/5,
                  Lower=n/6, Upper=(n+1)/6)
stopifnot(n[3]==3,n[4]==2)
print(out)
write.csv(out,"B4.csv",row.names=FALSE)
