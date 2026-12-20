package com.ecoquestra.entity;
import jakarta.persistence.*; import java.time.Instant;
@Entity public class PollutionReport {
 @Id @GeneratedValue(strategy=GenerationType.IDENTITY) public Long id;
 @ManyToOne(optional=false) public AppUser reporter;
 @Column(nullable=false,length=500) public String description;
 public double latitude; public double longitude;
 public String imagePath; public String status="REPORTED";
 public String severity="MODERATE"; public int priorityScore=45; public String priorityLevel="MODERATE";
 public Instant createdAt=Instant.now(); public Instant updatedAt=Instant.now();
 public PollutionReport(){}
}