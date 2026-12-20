package com.ecoquestra.service;
import com.ecoquestra.entity.*;import com.ecoquestra.repository.*;import org.springframework.beans.factory.annotation.Value;import org.springframework.stereotype.Service;import org.springframework.web.multipart.MultipartFile;import java.nio.file.*;import java.util.*;
@Service public class ReportService{
 private final ReportRepository reports;private final UserRepository users;private final PriorityService priority;private final String dir;
 public ReportService(ReportRepository r,UserRepository u,PriorityService p,@Value("${app.upload-dir}")String d){reports=r;users=u;priority=p;dir=d;}
 public PollutionReport create(String email,String desc,double lat,double lon,MultipartFile image)throws Exception{
  if(Math.abs(lat)>90||Math.abs(lon)>180)throw new IllegalArgumentException("Invalid GPS coordinates");if(image.isEmpty()||image.getSize()>8*1024*1024)throw new IllegalArgumentException("Image is empty or exceeds 8 MB");
  String ct=image.getContentType();if(ct==null||!List.of("image/jpeg","image/png","image/webp").contains(ct))throw new IllegalArgumentException("Only JPEG, PNG and WebP images are accepted");
  Path folder=Paths.get(dir).toAbsolutePath().normalize();Files.createDirectories(folder);String name=UUID.randomUUID()+".upload";Path dest=folder.resolve(name).normalize();if(!dest.startsWith(folder))throw new IllegalArgumentException("Invalid file path");image.transferTo(dest);
  PollutionReport r=new PollutionReport();r.reporter=users.findByEmail(email).orElseThrow();r.description=desc;r.latitude=lat;r.longitude=lon;r.imagePath="/uploads/"+name;r.severity="MODERATE";priority.assess(r,0,0);return reports.save(r);
 }
 public List<PollutionReport> all(){return reports.findAllByOrderByCreatedAtDesc();}
 public List<PollutionReport> mine(String email){return reports.findByReporterEmailOrderByCreatedAtDesc(email);}
}