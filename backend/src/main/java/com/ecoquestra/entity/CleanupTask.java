package com.ecoquestra.entity;
import jakarta.persistence.*; import java.time.Instant;
@Entity public class CleanupTask {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) public Long id;
 @OneToOne(optional=false) public PollutionReport report;
 @ManyToOne(optional=false) public AppUser assignedTeam;
 public String status="ASSIGNED"; public Instant createdAt=Instant.now();
 public CleanupTask(){}
 public CleanupTask(PollutionReport r,AppUser u){report=r;assignedTeam=u;}
}