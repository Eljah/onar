import java.nio.file.*;
import java.util.*;
public class Plot {
 public static void main(String[] a)throws Exception{
  Locale.setDefault(Locale.ROOT);
  List<String> lines=Files.readAllLines(Path.of("results/trace.csv"));
  StringBuilder out=new StringBuilder("""
  <svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1060 620" font-family="Arial,sans-serif" fill="#153835">
  <rect width="1060" height="620" fill="#fafbf8"/>
  <text x="65" y="48" font-size="26" font-weight="bold">ОНАР   /   Скорость корпуса при ходьбе на 17,6 м</text>
  <text x="65" y="80" font-size="17">Шаг 2,2 м · высота переноса стопы 12 см · расчётная облегчённая нога 2,2 т</text>
  """);
  for(int k=0;k<=1;k++){
   int base=286+k*230;
   out.append("<text font-size='18' font-weight='bold' x='65' y='"+(base-163)+"'>"+(k==0?"К дереву · без груза":"Назад · сосна 149,8 кг")+"</text>");
   for(int j=0;j<=2;j++)out.append("<path d='M95 "+(base-70*j)+"h910' stroke='#d1dcd8'/><text font-size='14' x='70' y='"+(base-70*j+5)+"'>"+j+"</text>");
   out.append("<path d='M95 "+(base-98)+"h910' stroke='#b35e19' stroke-width='2' stroke-dasharray='6 5'/>");
   out.append("<polyline stroke='"+(k==0?"#197467":"#305593")+"' stroke-width='2.5' fill='none' points='");
   for(int i=1;i<lines.size();i+=3){
    String[] r=lines.get(i).split(",");
    if(Integer.parseInt(r[0])!=k)continue;
    double t=Double.parseDouble(r[1]);
    if(t>=-3&&t<=17)out.append(String.format("%.2f,%.2f ",95+45.5*(t+3),base-70*Math.abs(Double.parseDouble(r[4]))));
   }
   out.append("'/>");
   for(int j=-2;j<=16;j+=2)out.append("<text font-size='14' x='"+(95+45.5*(j+3))+"' y='"+(base+20)+"' text-anchor='middle'>"+j+"</text>");
  }
  out.append("<text x='65' y='572' font-size='16'>По вертикали — модуль скорости таза, м/с. По горизонтали — секунды от начала первого шага.</text><text x='65' y='597' font-size='16' fill='#a35216'>Пунктир — ориентир 1,4 м/с. Показан расчёт для ровного основания, без препятствий.</text></svg>");
  Files.writeString(Path.of("results/speed.svg"),out);
 }
}
